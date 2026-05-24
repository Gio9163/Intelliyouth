import pymysql
pymysql.install_as_MySQLdb()

# Monkeypatch Django to support MariaDB 10.4 (bypass version check + disable RETURNING)
from django.db.backends.base import base as django_base
from django.db.backends.mysql import features as mysql_features

# Bypass version check to support MariaDB 10.4
_original_check_version = django_base.BaseDatabaseWrapper.check_database_version_supported

def _patched_check_version(self):
    """Bypass version check to support MariaDB 10.4"""
    if hasattr(self, '_version_check_patched'):
        return
    self._version_check_patched = True
    # Allow any version
    pass

django_base.BaseDatabaseWrapper.check_database_version_supported = _patched_check_version

# Disable RETURNING clause for MariaDB 10.4 compatibility
@property
def _patched_can_return_columns_from_insert(self):
    """Disable RETURNING for MariaDB 10.4 compatibility"""
    return False

@property
def _patched_can_return_rows_from_bulk_insert(self):
    """Disable RETURNING for MariaDB 10.4 compatibility"""
    return False

mysql_features.DatabaseFeatures.can_return_columns_from_insert = _patched_can_return_columns_from_insert
mysql_features.DatabaseFeatures.can_return_rows_from_bulk_insert = _patched_can_return_rows_from_bulk_insert
