"""Enumerations used across the Domain Engineering Model.

The values intentionally use the canonical strings from the corresponding
standards (ISA-95, ISA-88, RAMI 4.0, IEC 62443, IEC 61508, ISO 13849, ...),
so YAML files round-trip cleanly to and from technical specifications.
"""

from __future__ import annotations

from enum import Enum


class PurdueLevel(str, Enum):
    """Purdue Reference Model levels (ISA-95 §6, IEC 62264-1)."""

    L0_PROCESS = "L0_PROCESS"
    L1_SENSE_MANIPULATE = "L1_SENSE_MANIPULATE"
    L2_SUPERVISE = "L2_SUPERVISE"
    L3_MES = "L3_MES"
    L4_ENTERPRISE = "L4_ENTERPRISE"
    L5_INTERNET = "L5_INTERNET"


class RAMI4Layer(str, Enum):
    """RAMI 4.0 vertical layers (IEC PAS 63088)."""

    BUSINESS = "BUSINESS"
    FUNCTIONAL = "FUNCTIONAL"
    INFORMATION = "INFORMATION"
    COMMUNICATION = "COMMUNICATION"
    INTEGRATION = "INTEGRATION"
    ASSET = "ASSET"


class RAMI4LifeCycle(str, Enum):
    """RAMI 4.0 life-cycle / value-stream axis."""

    TYPE_DEVELOPMENT = "TYPE_DEVELOPMENT"
    TYPE_USAGE = "TYPE_USAGE"
    INSTANCE_PRODUCTION = "INSTANCE_PRODUCTION"
    INSTANCE_USAGE = "INSTANCE_USAGE"


class RAMI4Hierarchy(str, Enum):
    """RAMI 4.0 hierarchy axis (Product → Connected World)."""

    PRODUCT = "PRODUCT"
    FIELD_DEVICE = "FIELD_DEVICE"
    CONTROL_DEVICE = "CONTROL_DEVICE"
    STATION = "STATION"
    WORK_CENTER = "WORK_CENTER"
    ENTERPRISE = "ENTERPRISE"
    CONNECTED_WORLD = "CONNECTED_WORLD"


class SIL(str, Enum):
    """IEC 61508 Safety Integrity Level."""

    SIL_NONE = "NONE"
    SIL_1 = "SIL1"
    SIL_2 = "SIL2"
    SIL_3 = "SIL3"
    SIL_4 = "SIL4"


class PerformanceLevel(str, Enum):
    """ISO 13849 Performance Level."""

    PL_NONE = "NONE"
    PL_a = "a"
    PL_b = "b"
    PL_c = "c"
    PL_d = "d"
    PL_e = "e"


class SecurityLevel(str, Enum):
    """IEC 62443 Security Level (SL0–SL4)."""

    SL0 = "SL0"
    SL1 = "SL1"
    SL2 = "SL2"
    SL3 = "SL3"
    SL4 = "SL4"


class ZoneType(str, Enum):
    """IEC 62443-3-2 zone type."""

    ENTERPRISE = "enterprise"
    DMZ = "dmz"
    CONTROL = "control"
    SAFETY = "safety"
    WIRELESS = "wireless"
    REMOTE = "remote"


class RequirementType(str, Enum):
    """IEC/ISO/IEEE 29148 requirement category."""

    FUNCTIONAL = "FUNCTIONAL"
    PERFORMANCE = "PERFORMANCE"
    INTERFACE = "INTERFACE"
    CONSTRAINT = "CONSTRAINT"
    SAFETY = "SAFETY"
    SECURITY = "SECURITY"
    ENVIRONMENTAL = "ENVIRONMENTAL"


class InterfaceType(str, Enum):
    ELECTRICAL = "ELECTRICAL"
    MECHANICAL = "MECHANICAL"
    DATA = "DATA"
    FLUID = "FLUID"
    CONTROL = "CONTROL"


class ISA95Type(str, Enum):
    ENTERPRISE = "ENTERPRISE"
    SITE = "SITE"
    AREA = "AREA"
    WORK_CENTER = "WORK_CENTER"
    WORK_UNIT = "WORK_UNIT"


class ISA88Level(str, Enum):
    PROCEDURE = "PROCEDURE"
    UNIT_PROCEDURE = "UNIT_PROCEDURE"
    OPERATION = "OPERATION"
    PHASE = "PHASE"


class SignalType(str, Enum):
    DI = "DI"
    DO = "DO"
    AI = "AI"
    AO = "AO"
    PROFINET_TAG = "PROFINET_TAG"
    OPCUA_NODE = "OPCUA_NODE"
    ALARM = "ALARM"


class SoftwareComponentType(str, Enum):
    PLC_PROGRAM = "PLC_PROGRAM"
    SCADA = "SCADA"
    HMI = "HMI"
    MES = "MES"
    ML_MODEL = "ML_MODEL"
    GATEWAY = "GATEWAY"


class ArtifactType(str, Enum):
    REPORT = "REPORT"
    DRAWING = "DRAWING"
    SCHEMATIC = "SCHEMATIC"
    TEST_DATA = "TEST_DATA"


class CIType(str, Enum):
    HARDWARE = "HARDWARE"
    SOFTWARE = "SOFTWARE"
    FIRMWARE = "FIRMWARE"
    DOCUMENT = "DOCUMENT"


class BoundaryControlType(str, Enum):
    FIREWALL = "firewall"
    IDPS = "idps"
    DIODE = "diode"
    AIRGAP = "airgap"


class CommunicationProtocolType(str, Enum):
    PROFINET = "PROFINET"
    OPCUA = "OPCUA"
    MODBUS_TCP = "MODBUS_TCP"
    ETHERIP = "ETHERIP"
    ETHERCAT = "ETHERCAT"
    HTTP = "HTTP"
    MQTT = "MQTT"


class Verdict(str, Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    PARTIAL = "PARTIAL"
    WAIVED = "WAIVED"


class GateMilestone(str, Enum):
    PDR = "PDR"
    CDR = "CDR"
    FAT = "FAT"
    SAT = "SAT"
    IOQ = "IOQ"


class ChangeKind(str, Enum):
    ADDED = "ADDED"
    REMOVED = "REMOVED"
    MODIFIED = "MODIFIED"


class GenerationMode(str, Enum):
    AUTOMATED = "AUTOMATED"
    TEMPLATE_PLUS_DEM = "TEMPLATE_PLUS_DEM"
    HUMAN_AUTHORED_DEM_TRACED = "HUMAN_AUTHORED_DEM_TRACED"
