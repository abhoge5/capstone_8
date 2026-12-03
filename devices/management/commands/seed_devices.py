from django.core.management.base import BaseCommand
from devices.models import Device


SEED_DEVICES = (
	{
		'device_id': 'NP-RTR-001',
		'device_name': 'Chennai Core Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.20.1.11',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'NP-RTR-002',
		'device_name': 'Chennai Branch Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.20.1.12',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'NP-RTR-003',
		'device_name': 'Bengaluru Edge Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.20.1.13',
		'status': Device.Status.OFFLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'NP-RTR-004',
		'device_name': 'Hyderabad WAN Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.20.1.14',
		'status': Device.Status.ONLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'NP-RTR-005',
		'device_name': 'Mumbai Core Router',
		'device_type': Device.DeviceType.ROUTER,
		'ip_address': '10.20.1.15',
		'status': Device.Status.ONLINE,
		'location': 'Mumbai',
	},
	{
		'device_id': 'NP-SW-001',
		'device_name': 'Chennai Distribution Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.20.2.11',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'NP-SW-002',
		'device_name': 'Bengaluru Access Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.20.2.12',
		'status': Device.Status.ONLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'NP-SW-003',
		'device_name': 'Hyderabad Data Center Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.20.2.13',
		'status': Device.Status.ONLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'NP-SW-004',
		'device_name': 'Coimbatore Campus Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.20.2.14',
		'status': Device.Status.OFFLINE,
		'location': 'Coimbatore',
	},
	{
		'device_id': 'NP-SW-005',
		'device_name': 'Mumbai Aggregation Switch',
		'device_type': Device.DeviceType.SWITCH,
		'ip_address': '10.20.2.15',
		'status': Device.Status.ONLINE,
		'location': 'Mumbai',
	},
	{
		'device_id': 'NP-SRV-001',
		'device_name': 'Chennai DNS Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.20.3.11',
		'status': Device.Status.ONLINE,
		'location': 'Chennai',
	},
	{
		'device_id': 'NP-SRV-002',
		'device_name': 'Bengaluru Monitoring Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.20.3.12',
		'status': Device.Status.OFFLINE,
		'location': 'Bengaluru',
	},
	{
		'device_id': 'NP-SRV-003',
		'device_name': 'Hyderabad Database Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.20.3.13',
		'status': Device.Status.ONLINE,
		'location': 'Hyderabad',
	},
	{
		'device_id': 'NP-SRV-004',
		'device_name': 'Coimbatore Application Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.20.3.14',
		'status': Device.Status.ONLINE,
		'location': 'Coimbatore',
	},
	{
		'device_id': 'NP-SRV-005',
		'device_name': 'Mumbai Backup Server',
		'device_type': Device.DeviceType.SERVER,
		'ip_address': '10.20.3.15',
		'status': Device.Status.OFFLINE,
		'location': 'Mumbai',
	},
)


class Command(BaseCommand):
	help = 'Create the predefined NetPulse devices without changing existing records.'

	def handle(self, *args, **options):
		created_count = 0
		existing_count = 0

		for device_data in SEED_DEVICES:
			_, created = Device.objects.get_or_create(
				device_id=device_data['device_id'],
				defaults=device_data,
			)
			if created:
				created_count += 1
			else:
				existing_count += 1

		current_total = Device.objects.count()
		self.stdout.write(self.style.SUCCESS(
			f'Seed complete: created={created_count}, existing={existing_count}, '
			f'current total={current_total}.'
		))