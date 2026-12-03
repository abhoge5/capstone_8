from django.shortcuts import render
from django.db.models import Q
from .models import Device


def dashboard(request):
	total_devices = Device.objects.count()
	online_devices = Device.objects.filter(status=Device.Status.ONLINE).count()
	offline_devices = Device.objects.filter(status=Device.Status.OFFLINE).count()
	distinct_locations = Device.objects.values('location').distinct().count()

	return render(request, 'devices/dashboard.html', {
		'total_devices': total_devices,
		'online_devices': online_devices,
		'offline_devices': offline_devices,
		'distinct_locations': distinct_locations,
	})


def device_list(request):
	search_query = request.GET.get('q', '').strip()
	device_type = request.GET.get('device_type', '')
	status = request.GET.get('status', '')

	valid_device_types = Device.DeviceType.values
	valid_statuses = Device.Status.values
	if device_type not in valid_device_types:
		device_type = ''
	if status not in valid_statuses:
		status = ''

	devices = Device.objects.all()
	if search_query:
		devices = devices.filter(
			Q(device_name__icontains=search_query)
			| Q(device_id__icontains=search_query)
			| Q(ip_address__icontains=search_query)
			| Q(location__icontains=search_query)
		)
	if device_type:
		devices = devices.filter(device_type=device_type)
	if status:
		devices = devices.filter(status=status)

	return render(request, 'devices/device_list.html', {
		'devices': devices.order_by('device_id'),
		'search_query': search_query,
		'selected_device_type': device_type,
		'selected_status': status,
		'device_type_choices': Device.DeviceType.choices,
		'status_choices': Device.Status.choices,
	})
