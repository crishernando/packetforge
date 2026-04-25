"""Home-anchored install support for packetforge.

Provides resolution of ``APP_HOME`` (defaulting to ``~/.packetforge``),
install-mode classification (``link``, ``copy``, ``auto``), and
ACID-style writes to ``$APP_HOME/config/install.json``.
"""

from packetforge.install.home_anchor import (
    APP_HOME_ENV,
    DEFAULT_APP_HOME_NAME,
    InstallRecord,
    classify_mode,
    default_app_home,
    read_install_record,
    resolve_app_home,
    write_install_record,
)

__all__ = [
    "APP_HOME_ENV",
    "DEFAULT_APP_HOME_NAME",
    "InstallRecord",
    "classify_mode",
    "default_app_home",
    "read_install_record",
    "resolve_app_home",
    "write_install_record",
]
