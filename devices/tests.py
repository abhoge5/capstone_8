from io import StringIO
from django.contrib import admin
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from .models import Device


class DeviceModelTests(TestCase):
	def setUp(self):
		self.device_data = {
			'device_id': 'RTR-001',
			'device_name': 'Core Router',
			'device_type': Device.DeviceType.ROUTER,
			'ip_address': '192.0.2.1',
			'location': 'Network Room A',
		}

	def test_status_defaults_to_online(self):
		device = Device.objects.create(**self.device_data)

		self.assertEqual(device.status, Device.Status.ONLINE)
		self.assertIsNotNone(device.created_at)

	def test_device_id_must_be_unique(self):
		Device.objects.create(**self.device_data)

		with self.assertRaises(IntegrityError):
			with transaction.atomic():
				Device.objects.create(**self.device_data)

	def test_string_representation_includes_id_and_name(self):
		device = Device.objects.create(**self.device_data)

		self.assertEqual(str(device), 'RTR-001 - Core Router')


class DeviceAdminTests(TestCase):
	def test_device_is_registered_with_admin(self):
		self.assertIn(Device, admin.site._registry)


class DeviceFrontendTests(TestCase):
	def setUp(self):
		self.router = self.create_device(
			'RTR-001', 'Core Router', Device.DeviceType.ROUTER,
			'192.0.2.1', Device.Status.ONLINE, 'North Hub',
		)
		self.switch = self.create_device(
			'SWT-002', 'Access Switch', Device.DeviceType.SWITCH,
			'192.0.2.2', Device.Status.ONLINE, 'North Hub',
		)
		self.server = self.create_device(
			'SRV-003', 'Billing Server', Device.DeviceType.SERVER,
			'198.51.100.8', Device.Status.OFFLINE, 'South Hub',
		)

	def create_device(self, device_id, name, device_type, ip_address, status, location):
		return Device.objects.create(
			device_id=device_id,
			device_name=name,
			device_type=device_type,
			ip_address=ip_address,
			status=status,
			location=location,
		)

	def test_dashboard_shows_live_device_and_location_counts(self):
		response = self.client.get(reverse('dashboard'))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.context['total_devices'], 3)
		self.assertEqual(response.context['online_devices'], 2)
		self.assertEqual(response.context['offline_devices'], 1)
		self.assertEqual(response.context['distinct_locations'], 2)

	def test_inventory_lists_device_fields_and_admin_add_link(self):
		response = self.client.get(reverse('device-list'))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, self.router.device_id)
		self.assertContains(response, self.router.device_name)
		self.assertContains(response, self.router.ip_address)
		self.assertContains(response, 'Location')
		self.assertContains(response, reverse('admin:devices_device_add'))

	def test_search_matches_name_id_ip_and_location(self):
		for query in ('Core Router', 'RTR-001', '192.0.2.1'):
			with self.subTest(query=query):
				response = self.client.get(reverse('device-list'), {'q': query})
				self.assertEqual(list(response.context['devices']), [self.router])

		response = self.client.get(reverse('device-list'), {'q': 'South Hub'})
		self.assertEqual(list(response.context['devices']), [self.server])

	def test_type_and_status_filters_can_be_combined(self):
		response = self.client.get(reverse('device-list'), {
			'device_type': Device.DeviceType.SERVER,
			'status': Device.Status.OFFLINE,
		})

		self.assertEqual(list(response.context['devices']), [self.server])
		self.assertContains(response, 'selected')

	def test_inventory_shows_empty_state(self):
		Device.objects.all().delete()

		response = self.client.get(reverse('device-list'))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'No devices found')
		self.assertContains(response, 'Try changing your search or filters')


class SeedDevicesCommandTests(TestCase):
	def run_seed_command(self):
		output = StringIO()
		call_command('seed_devices', stdout=output)
		return output.getvalue()

	def test_seed_creates_expected_counts(self):
		output = self.run_seed_command()

		self.assertEqual(Device.objects.count(), 15)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.ROUTER).count(), 5)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.SWITCH).count(), 5)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.SERVER).count(), 5)
		self.assertEqual(Device.objects.filter(status=Device.Status.ONLINE).count(), 11)
		self.assertEqual(Device.objects.filter(status=Device.Status.OFFLINE).count(), 4)
		self.assertEqual(Device.objects.values('location').distinct().count(), 5)
		self.assertIn('created=15, existing=0, current total=15', output)

	def test_seed_command_is_idempotent(self):
		self.run_seed_command()
		output = self.run_seed_command()

		self.assertEqual(Device.objects.count(), 15)
		self.assertIn('created=0, existing=15, current total=15', output)

	def test_seed_preserves_existing_and_colliding_learner_records(self):
		seed_id_collision = Device.objects.create(
			device_id='NP-RTR-001',
			device_name='Learner-owned router',
			device_type=Device.DeviceType.ROUTER,
			ip_address='172.16.0.10',
			status=Device.Status.OFFLINE,
			location='Learner Lab',
		)
		unrelated_device = Device.objects.create(
			device_id='LAB-099',
			device_name='Learner lab switch',
			device_type=Device.DeviceType.SWITCH,
			ip_address='172.16.0.99',
			status=Device.Status.ONLINE,
			location='Learner Lab',
		)
		output = self.run_seed_command()

		seed_id_collision.refresh_from_db()
		self.assertEqual(seed_id_collision.device_name, 'Learner-owned router')
		self.assertEqual(seed_id_collision.ip_address, '172.16.0.10')
		self.assertEqual(seed_id_collision.status, Device.Status.OFFLINE)
		self.assertTrue(Device.objects.filter(pk=unrelated_device.pk).exists())
		self.assertEqual(Device.objects.count(), 16)
		self.assertIn('created=14, existing=1, current total=16', output)

	def test_seeded_devices_support_expected_orm_filters(self):
		self.run_seed_command()

		self.assertEqual(Device.objects.all().count(), 15)
		self.assertEqual(Device.objects.filter(status=Device.Status.ONLINE).count(), 11)
		self.assertEqual(Device.objects.filter(device_type=Device.DeviceType.ROUTER).count(), 5)
		self.assertEqual(Device.objects.filter(location='Coimbatore').count(), 2)
		self.assertEqual(
			Device.objects.filter(device_name__icontains='core').count(),
			2,
		)
