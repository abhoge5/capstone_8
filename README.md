# NetPulse Django Backend

An independent Django backend for the NetPulse network-monitoring capstone. It uses Django's built-in admin and a local SQLite database. It does not connect to another application or database.

## Requirements

- Python 3.12 or newer (required by the pinned Django release)
- Windows PowerShell, macOS, or Linux

Check Python is available:

```powershell
py --version
```

### Windows PowerShell setup

From the project root, create and activate a virtual environment, then install dependencies:

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The execution-policy command affects only the current PowerShell process. If Python's launcher (`py`) is unavailable, use `python` in its place.

### macOS or Linux setup

```sh
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Database and migrations

The project uses Django's default SQLite backend. The database file is `db.sqlite3` in the project root and is excluded from version control.

Run the model and migration checks, then apply migrations:

```sh
python manage.py check
python manage.py makemigrations
python manage.py migrate
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
```

The `devices` app defines a `Device` with a unique device ID, name, type (Router, Switch, or Server), IP address, status (Online by default or Offline), location, and creation timestamp.

## Django ORM

Open the Django shell:

```sh
python manage.py shell
```

For example, create and query a device (replace values with the device information you intend to store):

```python
from devices.models import Device

device = Device.objects.create(
    device_id="RTR-001",
    device_name="Core Router",
    device_type=Device.DeviceType.ROUTER,
    ip_address="192.0.2.1",
    location="Network Room A",
)
Device.objects.all()
Device.objects.filter(status=Device.Status.ONLINE)
```

Exit the shell with `exit()`.

## Django Admin

Create an administrator interactively. Django will prompt for the username, email, and password; credentials are not stored in the project:

```sh
python manage.py createsuperuser
```

Start the development server on port 8085 and open `http://127.0.0.1:8085/admin/`:

```sh
python manage.py runserver 127.0.0.1:8085
```

Sign in with the superuser you created. The Devices admin supports Django's built-in create, view, update, and delete workflows, with columns for device ID, name, type, IP, status, and location; search by ID, name, or IP; filters by type and status; and ordering by device ID.

## Server-rendered frontend

- `/` displays device, status, and distinct-location counts from the database.
- `/devices/` displays inventory and supports GET search by name, ID, IP address, or location, plus type and status filters.
- `/admin/` remains the built-in Django Admin. The inventory's **Add device** link opens the Django Admin creation form.

The frontend follows Django's Model-Template-View (MTV) request flow: **browser -> URL -> view -> model/ORM -> SQLite -> template -> browser**. The URL resolver selects a view; the view queries the `Device` model through Django's ORM; SQLite provides the records; and the view passes results to a Django template for server-side rendering.

## Seed devices

Run the idempotent management command to add the 15 predefined network devices:

```sh
python manage.py seed_devices
```

The command uses `get_or_create(device_id=..., defaults=...)`. It creates missing seed IDs and leaves any existing records, including records that happen to use a seed ID, unchanged. It reports created, existing, and current total counts. On an empty database, the dashboard shows 15 total devices, 11 online, 4 offline, and 5 distinct locations. Existing learner records remain part of the actual dashboard totals.

## ORM examples

Open the shell with `python manage.py shell` and query the seeded devices:

```python
from devices.models import Device

Device.objects.all()
Device.objects.count()
Device.objects.filter(status=Device.Status.ONLINE)
Device.objects.filter(device_type=Device.DeviceType.ROUTER)
Device.objects.filter(location='Chennai')
Device.objects.filter(device_name__icontains='core')
```

These QuerySets map to SQL operations: `all()` selects rows, `count()` issues a count aggregate, and `filter()` adds `WHERE` conditions. `icontains` becomes a case-insensitive substring match. Django builds parameterized SQL for the configured SQLite database and returns model instances or aggregate values.

## Screenshot checklist

- [ ] Empty dashboard before seeding: all four metrics show zero.
- [ ] Seeded dashboard: metrics show totals from the database.
- [ ] Inventory with all seven columns and at least one device row.
- [ ] Inventory search plus type and status filters applied; Clear resets them.
- [ ] Add Device opens the Django Admin creation form.
- [ ] Django Admin device list with search and type/status filters visible.

## Tests

Run all model, admin, and frontend tests with:

```sh
python manage.py test
```# capstone_8
# capstone_8
