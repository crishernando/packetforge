"""Build the aero-composite-cell DEM under examples/arch/aerocomposite-cell/dem.

This script is tooling — checked in so contributors can re-build the example.
The resulting YAML files are committed; running this script overwrites them
deterministically.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from packetforge_arch.dem.enums import (  # noqa: E402
    BoundaryControlType,
    CIType,
    CommunicationProtocolType,
    GateMilestone,
    ISA88Level,
    ISA95Type,
    InterfaceType,
    PerformanceLevel,
    PurdueLevel,
    RAMI4Hierarchy,
    RAMI4Layer,
    RAMI4LifeCycle,
    RequirementType,
    SIL,
    SecurityLevel,
    SignalType,
    SoftwareComponentType,
    Verdict,
    ZoneType,
)
from packetforge_arch.dem.models import (  # noqa: E402
    AcceptanceCriteria,
    CommunicationProtocol,
    ConfigurationItem,
    DeploymentNode,
    Hazard,
    Interface,
    InterfaceControlDocument,
    LogicalSubsystem,
    NetworkBoundaryControl,
    NetworkZone,
    PhysicalElement,
    RAMI4Coordinate,
    Requirement,
    RiskControl,
    SafetyFunction,
    Signal,
    SoftwareComponent,
    StandardClause,
    StateMachineModel,
    StateTransition,
    Stakeholder,
    TestCase,
    VerificationEvent,
)
from packetforge_arch.dem.store import DEMStore  # noqa: E402

OUT = ROOT / "examples" / "arch" / "aerocomposite-cell" / "dem"


def std(sid: str, clause: str = "*", intent: str = "") -> StandardClause:
    return StandardClause(standard_id=sid, clause=clause, intent=intent)


def build() -> list:
    elements: list = []

    # ---- Stakeholders --------------------------------------------------
    elements += [
        Stakeholder(id="STK-OPS", role="Production operator", organization="Customer ops",
                    description="Runs the cell day-to-day"),
        Stakeholder(id="STK-SAFETY", role="Safety engineer", organization="OEM safety team",
                    description="Owns risk assessment"),
        Stakeholder(id="STK-MAINT", role="Maintenance technician", organization="Customer maintenance",
                    description="Performs preventive and corrective maintenance"),
    ]

    # ---- Operational subsystems (ISA-95) -------------------------------
    elements += [
        LogicalSubsystem(id="LS-CELL", isa95_type=ISA95Type.WORK_CENTER,
                         description="Aero-Composite Lay-up Cell",
                         children_ids=["LS-ROBOT", "LS-ATL", "LS-INSP", "LS-SAFETY",
                                       "LS-NETWORK", "LS-VISION"]),
        LogicalSubsystem(id="LS-ROBOT", isa95_type=ISA95Type.WORK_UNIT,
                         description="Robot loader/unloader", parent_id="LS-CELL"),
        LogicalSubsystem(id="LS-ATL", isa95_type=ISA95Type.WORK_UNIT,
                         description="Automated Tape Laying gantry", parent_id="LS-CELL"),
        LogicalSubsystem(id="LS-INSP", isa95_type=ISA95Type.WORK_UNIT,
                         description="Laser scanner inspection station", parent_id="LS-CELL"),
        LogicalSubsystem(id="LS-SAFETY", isa95_type=ISA95Type.WORK_UNIT,
                         description="Safety subsystem (light curtain, area scanner, e-stop)",
                         parent_id="LS-CELL"),
        LogicalSubsystem(id="LS-NETWORK", isa95_type=ISA95Type.WORK_UNIT,
                         description="Network: PROFINET + OPC UA + isolated safety bus",
                         parent_id="LS-CELL"),
        LogicalSubsystem(id="LS-VISION", isa95_type=ISA95Type.WORK_UNIT,
                         description="Vision + dimensional measurement", parent_id="LS-CELL"),
        LogicalSubsystem(id="LS-MES-LINK", isa95_type=ISA95Type.WORK_UNIT,
                         description="MES integration link", parent_id="LS-CELL"),
    ]

    # ---- Requirements (12) ---------------------------------------------
    elements += [
        Requirement(id="REQ-FUN-001", requirement_type=RequirementType.FUNCTIONAL,
                    statement="The cell shall lay tape with positional accuracy within ±0.5 mm.",
                    description="Lay-up positional accuracy",
                    standards=[std("IEC-29148", "§9.5", "Functional req")]),
        Requirement(id="REQ-FUN-002", requirement_type=RequirementType.FUNCTIONAL,
                    statement="The robot shall load and unload parts within 30 s per cycle.",
                    description="Robot cycle time",
                    standards=[std("IEC-29148", "§9.5")]),
        Requirement(id="REQ-PER-001", requirement_type=RequirementType.PERFORMANCE,
                    statement="Cell takt time shall not exceed 600 s per panel.",
                    description="Takt time", standards=[std("IEC-29148", "§9.6")]),
        Requirement(id="REQ-INT-001", requirement_type=RequirementType.INTERFACE,
                    statement="The cell shall expose an OPC UA server with all process variables.",
                    description="OPC UA northbound interface",
                    standards=[std("IEC-29148", "§9.7"), std("IEC-62264-2", "§5")]),
        Requirement(id="REQ-CON-001", requirement_type=RequirementType.CONSTRAINT,
                    statement="The cell shall fit within 8 m x 6 m footprint.",
                    description="Footprint", standards=[std("IEC-29148", "§9.8")]),
        Requirement(id="REQ-SAF-001", requirement_type=RequirementType.SAFETY,
                    statement="An e-stop must achieve a Cat-0 stop within 200 ms.",
                    description="Emergency stop response time",
                    standards=[std("ISO-13849-1", "§4"), std("IEC-62061", "§5")]),
        Requirement(id="REQ-SAF-002", requirement_type=RequirementType.SAFETY,
                    statement="The light curtain breach shall trigger a Cat-1 stop.",
                    description="Light curtain stop",
                    standards=[std("ISO-13849-1", "§4")]),
        Requirement(id="REQ-SEC-001", requirement_type=RequirementType.SECURITY,
                    statement="Control zone shall achieve SL-T 2 per IEC 62443-3-3.",
                    description="Control zone target SL",
                    standards=[std("IEC-62443-3-2", "§4"), std("IEC-62443-3-3", "FR1..FR7")]),
        Requirement(id="REQ-SEC-002", requirement_type=RequirementType.SECURITY,
                    statement="DMZ to control conduit shall enforce stateful firewall.",
                    description="DMZ conduit",
                    standards=[std("IEC-62443-3-2", "§4")]),
        Requirement(id="REQ-ENV-001", requirement_type=RequirementType.ENVIRONMENTAL,
                    statement="The cell shall operate at 18-30 °C and 30-70% RH.",
                    description="Operating environment",
                    standards=[std("IEC-29148", "§9.9")]),
        Requirement(id="REQ-FUN-003", requirement_type=RequirementType.FUNCTIONAL,
                    statement="Inspection shall report dimensional defects ≥0.1 mm.",
                    description="Inspection sensitivity",
                    standards=[std("AS9100D", "§8")]),
        Requirement(id="REQ-FUN-004", requirement_type=RequirementType.FUNCTIONAL,
                    statement="Vision shall classify part orientation with ≥99% accuracy.",
                    description="Vision orientation accuracy"),
    ]

    # ---- Physical elements + RAMI 4.0 ----------------------------------
    rami_station = RAMI4Coordinate(layer=RAMI4Layer.ASSET,
                                   life_cycle=RAMI4LifeCycle.INSTANCE_USAGE,
                                   hierarchy=RAMI4Hierarchy.STATION)
    elements += [
        PhysicalElement(id="PHY-ROBOT-01", manufacturer="ACME Robotics", model="LR-180",
                        serial="SN-0001", location="Cell A1",
                        description="6-DOF loader/unloader",
                        rami4=rami_station,
                        standards=[std("RAMI-4.0", "Asset")]),
        PhysicalElement(id="PHY-ATL-01", manufacturer="LayMaster", model="ATL-G3",
                        serial="SN-1011", location="Cell A2",
                        description="Automated Tape Laying head",
                        rami4=rami_station,
                        standards=[std("RAMI-4.0", "Asset")]),
        PhysicalElement(id="PHY-SCAN-01", manufacturer="ScanCo", model="LZ-700",
                        serial="SN-2022", location="Cell A3",
                        description="Laser scanner inspection",
                        rami4=rami_station),
        PhysicalElement(id="PHY-LIGHTCURTAIN-01", manufacturer="SafeLight", model="LC-220",
                        serial="SN-3033", location="Cell perimeter",
                        description="Type-4 light curtain",
                        rami4=rami_station),
        PhysicalElement(id="PHY-AREASCAN-01", manufacturer="SafeLight", model="AS-540",
                        serial="SN-3034", location="Cell perimeter",
                        description="Area scanner",
                        rami4=rami_station),
    ]

    # ---- Deployment nodes ----------------------------------------------
    elements += [
        DeploymentNode(id="DN-PLC-CONTROL", network_address="10.10.1.10", operating_system="Vendor RTOS",
                       role="Control PLC", safety_rated=False,
                       description="Main control PLC"),
        DeploymentNode(id="DN-PLC-SAFETY", network_address="10.10.2.10", operating_system="Safety RTOS",
                       role="Safety PLC", safety_rated=True,
                       description="Cat-3 safety PLC", standards=[std("ISO-13849-1", "§6.2")]),
    ]

    # ---- Signals (sample) ----------------------------------------------
    elements += [
        Signal(id="SIG-ESTOP", signal_type=SignalType.DI,
               engineering_unit="bool", uns_path="cell/safety/estop",
               description="E-stop chain"),
        Signal(id="SIG-LC-BREACH", signal_type=SignalType.DI,
               engineering_unit="bool", uns_path="cell/safety/light_curtain",
               description="Light curtain breach"),
        Signal(id="SIG-ATL-TEMP", signal_type=SignalType.AI,
               engineering_unit="degC", range_min=0.0, range_max=120.0, deadband=0.5,
               uns_path="cell/atl/temperature", description="ATL head temperature"),
        Signal(id="SIG-ROBOT-AXIS-1", signal_type=SignalType.PROFINET_TAG,
               engineering_unit="deg", range_min=-180.0, range_max=180.0, deadband=0.1,
               uns_path="cell/robot/axis1", description="Robot axis 1 angle"),
        Signal(id="SIG-CYCLE-OK", signal_type=SignalType.OPCUA_NODE,
               engineering_unit="bool", uns_path="cell/cycle/ok",
               description="Cycle OK to MES"),
    ]

    # ---- Software components -------------------------------------------
    elements += [
        SoftwareComponent(id="SW-PLC-MAIN", component_type=SoftwareComponentType.PLC_PROGRAM,
                          language="IEC 61131-3 ST", repository="git@example.com:plc-main.git",
                          description="Cell main controller"),
        SoftwareComponent(id="SW-HMI", component_type=SoftwareComponentType.HMI,
                          language="WPF", repository="git@example.com:hmi.git",
                          description="Operator HMI", standards=[std("ISA-101", "§5")]),
        SoftwareComponent(id="SW-OPCUA", component_type=SoftwareComponentType.GATEWAY,
                          language="C++", repository="git@example.com:opcua-gw.git",
                          description="OPC UA northbound gateway"),
    ]

    # ---- State machines ------------------------------------------------
    elements += [
        StateMachineModel(
            id="SM-CELL-MODE",
            description="Cell operating mode (PackML-style)",
            states=["IDLE", "STARTING", "RUNNING", "HOLDING", "STOPPING", "STOPPED", "ABORTED"],
            initial_state="IDLE",
            transitions=[
                StateTransition(source="IDLE", target="STARTING", event="START"),
                StateTransition(source="STARTING", target="RUNNING", event="STARTED"),
                StateTransition(source="RUNNING", target="HOLDING", event="HOLD"),
                StateTransition(source="HOLDING", target="RUNNING", event="UNHOLD"),
                StateTransition(source="RUNNING", target="STOPPING", event="STOP"),
                StateTransition(source="STOPPING", target="STOPPED", event="STOPPED"),
                StateTransition(source="RUNNING", target="ABORTED", event="ABORT", guard="estop"),
            ],
        ),
        StateMachineModel(
            id="SM-ATL-PHASE",
            description="ATL ISA-88 phase state machine",
            states=["IDLE", "RUN", "COMPLETE", "HOLD", "ABORT"],
            initial_state="IDLE",
            transitions=[
                StateTransition(source="IDLE", target="RUN", event="START"),
                StateTransition(source="RUN", target="COMPLETE", event="DONE"),
                StateTransition(source="RUN", target="HOLD", event="HOLD"),
                StateTransition(source="HOLD", target="RUN", event="RESUME"),
                StateTransition(source="RUN", target="ABORT", event="ABORT"),
            ],
            standards=[std("IEC-61512-1", "§5.4", "ISA-88 phase SM")],
        ),
    ]

    # ---- Network zones (4) + boundary controls -------------------------
    elements += [
        NetworkZone(id="NZ-ENT", purdue_level=PurdueLevel.L4_ENTERPRISE,
                    security_level=SecurityLevel.SL2, zone_type=ZoneType.ENTERPRISE,
                    description="Enterprise zone",
                    standards=[std("IEC-62443-3-2", "§4")]),
        NetworkZone(id="NZ-DMZ", purdue_level=PurdueLevel.L3_MES,
                    security_level=SecurityLevel.SL2, zone_type=ZoneType.DMZ,
                    description="OT DMZ",
                    standards=[std("IEC-62443-3-2", "§4")]),
        NetworkZone(id="NZ-CTRL", purdue_level=PurdueLevel.L2_SUPERVISE,
                    security_level=SecurityLevel.SL2, zone_type=ZoneType.CONTROL,
                    description="Control zone",
                    standards=[std("IEC-62443-3-2", "§4")]),
        NetworkZone(id="NZ-SAFE", purdue_level=PurdueLevel.L1_SENSE_MANIPULATE,
                    security_level=SecurityLevel.SL3, zone_type=ZoneType.SAFETY,
                    description="Isolated safety bus",
                    standards=[std("IEC-62443-3-2", "§4")]),
        NetworkBoundaryControl(id="NBC-ENT-DMZ", control_type=BoundaryControlType.FIREWALL,
                               from_zone="NZ-ENT", to_zone="NZ-DMZ",
                               description="Stateful firewall"),
        NetworkBoundaryControl(id="NBC-DMZ-CTRL", control_type=BoundaryControlType.FIREWALL,
                               from_zone="NZ-DMZ", to_zone="NZ-CTRL",
                               description="Inspection firewall + IDPS"),
        NetworkBoundaryControl(id="NBC-CTRL-SAFE", control_type=BoundaryControlType.AIRGAP,
                               from_zone="NZ-CTRL", to_zone="NZ-SAFE",
                               description="Hard-wired safety bus, no routed IP"),
        CommunicationProtocol(id="CP-PROFINET",
                              protocol_type=CommunicationProtocolType.PROFINET,
                              cipher_suite="n/a", auth_mode="device-id",
                              description="PROFINET RT in control zone"),
        CommunicationProtocol(id="CP-OPCUA",
                              protocol_type=CommunicationProtocolType.OPCUA,
                              cipher_suite="Basic256Sha256",
                              auth_mode="X.509",
                              description="OPC UA northbound"),
    ]

    # ---- Interfaces (15) -----------------------------------------------
    iface_specs = [
        ("IF-ROBOT-PLC", InterfaceType.CONTROL, "PHY-ROBOT-01", "DN-PLC-CONTROL", "PROFINET", "Robot ↔ Control PLC"),
        ("IF-ATL-PLC", InterfaceType.CONTROL, "PHY-ATL-01", "DN-PLC-CONTROL", "PROFINET", "ATL ↔ Control PLC"),
        ("IF-SCAN-PLC", InterfaceType.DATA, "PHY-SCAN-01", "DN-PLC-CONTROL", "OPCUA", "Scanner ↔ PLC"),
        ("IF-LC-SAFETYPLC", InterfaceType.CONTROL, "PHY-LIGHTCURTAIN-01", "DN-PLC-SAFETY", "Hardwired", "Light curtain"),
        ("IF-AREASCAN-SAFETYPLC", InterfaceType.CONTROL, "PHY-AREASCAN-01", "DN-PLC-SAFETY", "Hardwired", "Area scanner"),
        ("IF-PLC-SAFETYPLC", InterfaceType.DATA, "DN-PLC-CONTROL", "DN-PLC-SAFETY", "PROFIsafe", "Control ↔ safety"),
        ("IF-PLC-OPCUA", InterfaceType.DATA, "DN-PLC-CONTROL", "SW-OPCUA", "OPCUA", "PLC ↔ OPC UA gateway"),
        ("IF-OPCUA-MES", InterfaceType.DATA, "SW-OPCUA", "LS-MES-LINK", "OPCUA", "OPC UA northbound"),
        ("IF-HMI-PLC", InterfaceType.DATA, "SW-HMI", "DN-PLC-CONTROL", "OPCUA", "HMI ↔ PLC"),
        ("IF-VISION-PLC", InterfaceType.DATA, "LS-VISION", "DN-PLC-CONTROL", "OPCUA", "Vision ↔ PLC"),
        ("IF-PLC-AIRSUPPLY", InterfaceType.FLUID, "DN-PLC-CONTROL", "PHY-ATL-01", "pneumatic", "Air supply"),
        ("IF-ROBOT-MECH", InterfaceType.MECHANICAL, "PHY-ROBOT-01", "PHY-ATL-01", "tooling", "Mechanical handoff"),
        ("IF-PLC-POWER", InterfaceType.ELECTRICAL, "DN-PLC-CONTROL", "PHY-ROBOT-01", "24VDC", "Power"),
        ("IF-ESTOP-CHAIN", InterfaceType.ELECTRICAL, "PHY-LIGHTCURTAIN-01", "DN-PLC-SAFETY", "ESTOP", "E-stop chain"),
        ("IF-VISION-MES", InterfaceType.DATA, "LS-VISION", "LS-MES-LINK", "MQTT", "Vision verdict to MES"),
    ]
    for iid, itype, src, tgt, proto, desc in iface_specs:
        elements.append(
            Interface(
                id=iid,
                interface_type=itype,
                source_id=src,
                target_id=tgt,
                protocol=proto,
                description=desc,
                standards=[std("IEC-29148", "§9.7")],
            )
        )
        elements.append(
            InterfaceControlDocument(
                id=f"ICD-{iid.removeprefix('IF-')}",
                interface_id=iid,
                description=f"Interface Control Document for {iid}",
                sections=["Purpose", "Physical layer", "Protocol", "Failure modes"],
                standards=[std("IEC-29148", "§9.7")],
            )
        )

    # ---- Hazards + risk controls + safety functions (6) ----------------
    elements += [
        Hazard(id="HAZ-CRUSH", severity="S2", frequency="F2", exposure="E2", avoidance="A1",
               description="Crush hazard during robot motion",
               initial_risk="High", residual_risk="Low",
               standards=[std("ANSI-B11", "§5"), std("IEC-60812", "§5")]),
        Hazard(id="HAZ-LASER", severity="S2", frequency="F1", exposure="E1", avoidance="A1",
               description="Eye exposure to inspection laser",
               initial_risk="Med", residual_risk="Low"),
        Hazard(id="HAZ-PINCH", severity="S1", frequency="F2", exposure="E2", avoidance="A2",
               description="Finger pinch at tooling handoff",
               initial_risk="Low", residual_risk="VeryLow"),
        RiskControl(id="RC-LIGHT-CURTAIN", hazard_id="HAZ-CRUSH", control_type="GUARD",
                    description="Light curtain Type-4 in front of robot envelope"),
        RiskControl(id="RC-AREA-SCANNER", hazard_id="HAZ-CRUSH", control_type="GUARD",
                    description="Area scanner around cell perimeter"),
        RiskControl(id="RC-LASER-ENCLOSURE", hazard_id="HAZ-LASER", control_type="DESIGN",
                    description="Class-1 enclosure for laser scanner"),
        SafetyFunction(id="SF-ESTOP", required_sil=SIL.SIL_2, achieved_sil=SIL.SIL_2,
                       required_pl=PerformanceLevel.PL_d, achieved_pl=PerformanceLevel.PL_d,
                       sistema_link="sistema://sf-estop", response_time_ms=180.0,
                       description="Cat-0 emergency stop",
                       standards=[std("IEC-62061", "§5"), std("ISO-13849-1", "§4")]),
        SafetyFunction(id="SF-LC-STOP", required_sil=SIL.SIL_2, achieved_sil=SIL.SIL_2,
                       required_pl=PerformanceLevel.PL_d, achieved_pl=PerformanceLevel.PL_d,
                       sistema_link="sistema://sf-lcstop", response_time_ms=150.0,
                       description="Light-curtain triggered stop",
                       standards=[std("ISO-13849-1", "§4")]),
        SafetyFunction(id="SF-AREASCAN-SLOW", required_sil=SIL.SIL_1, achieved_sil=SIL.SIL_1,
                       required_pl=PerformanceLevel.PL_c, achieved_pl=PerformanceLevel.PL_c,
                       sistema_link="sistema://sf-areaslow", response_time_ms=250.0,
                       description="Area scanner triggers slow-speed mode",
                       standards=[std("ISO-13849-1", "§4")]),
        SafetyFunction(id="SF-LASER-INTERLOCK", required_sil=SIL.SIL_1, achieved_sil=SIL.SIL_1,
                       required_pl=PerformanceLevel.PL_c, achieved_pl=PerformanceLevel.PL_c,
                       sistema_link="sistema://sf-laserilk", response_time_ms=100.0,
                       description="Laser interlock when door open",
                       standards=[std("ISO-13849-1", "§4")]),
        SafetyFunction(id="SF-OVERSPEED", required_sil=SIL.SIL_2, achieved_sil=SIL.SIL_2,
                       required_pl=PerformanceLevel.PL_d, achieved_pl=PerformanceLevel.PL_d,
                       sistema_link="sistema://sf-overspeed", response_time_ms=200.0,
                       description="Robot overspeed monitor",
                       standards=[std("IEC-62061", "§5")]),
        SafetyFunction(id="SF-TOOL-PINCH", required_sil=SIL.SIL_1, achieved_sil=SIL.SIL_1,
                       required_pl=PerformanceLevel.PL_c, achieved_pl=PerformanceLevel.PL_c,
                       sistema_link="sistema://sf-toolpinch", response_time_ms=300.0,
                       description="Tool pinch detection",
                       standards=[std("ISO-13849-1", "§4")]),
    ]

    # ---- Test cases (8) + acceptance criteria + verification events ----
    test_cases = [
        ("TC-FUN-001", ["REQ-FUN-001"], "lay-up positional accuracy within ±0.5 mm"),
        ("TC-FUN-002", ["REQ-FUN-002"], "robot cycle time < 30 s"),
        ("TC-PER-001", ["REQ-PER-001"], "takt time < 600 s for 5 panels"),
        ("TC-INT-001", ["REQ-INT-001"], "OPC UA server reachable, all variables published"),
        ("TC-SAF-001", ["REQ-SAF-001"], "e-stop response time < 200 ms (10 trials)"),
        ("TC-SAF-002", ["REQ-SAF-002"], "light curtain breach -> Cat-1 stop (10 trials)"),
        ("TC-SEC-001", ["REQ-SEC-001"], "control zone passes IEC 62443-3-3 SL2 checklist"),
        ("TC-FUN-003", ["REQ-FUN-003"], "scanner detects 0.1 mm step gauge"),
    ]
    for tc_id, reqs, outcome in test_cases:
        elements.append(
            TestCase(id=tc_id, requirement_ids=reqs, expected_outcome=outcome,
                     description=f"Test case for {','.join(reqs)}",
                     standards=[std("IEEE-829")])
        )

    elements += [
        AcceptanceCriteria(id="AC-PDR", milestone=GateMilestone.PDR,
                           gate_requirements=[r for r in [r.id for r in [] ] ],
                           witness_required=False, open_waivers_allowed=True,
                           description="PDR acceptance criteria"),
        AcceptanceCriteria(id="AC-CDR", milestone=GateMilestone.CDR,
                           gate_requirements=["REQ-FUN-001", "REQ-SAF-001", "REQ-SEC-001"],
                           witness_required=True, open_waivers_allowed=True,
                           description="CDR acceptance criteria"),
        AcceptanceCriteria(id="AC-FAT", milestone=GateMilestone.FAT,
                           gate_requirements=["REQ-FUN-001", "REQ-FUN-002", "REQ-PER-001",
                                              "REQ-INT-001", "REQ-SAF-001", "REQ-SAF-002"],
                           witness_required=True, open_waivers_allowed=False,
                           description="FAT acceptance criteria"),
        AcceptanceCriteria(id="AC-SAT", milestone=GateMilestone.SAT,
                           gate_requirements=["REQ-FUN-001", "REQ-FUN-002", "REQ-PER-001",
                                              "REQ-SAF-001", "REQ-SAF-002", "REQ-SEC-001"],
                           witness_required=True, open_waivers_allowed=False,
                           description="SAT acceptance criteria"),
        # Pre-populated FAT events (so FAT gate passes)
        VerificationEvent(id="VE-FUN-001-FAT", test_case_id="TC-FUN-001",
                          verdict=Verdict.PASS, witness="STK-OPS",
                          evidence="evidence/fat-fun-001.pdf",
                          description="FAT result for TC-FUN-001"),
        VerificationEvent(id="VE-FUN-002-FAT", test_case_id="TC-FUN-002",
                          verdict=Verdict.PASS, witness="STK-OPS",
                          evidence="evidence/fat-fun-002.pdf",
                          description="FAT result for TC-FUN-002"),
        VerificationEvent(id="VE-PER-001-FAT", test_case_id="TC-PER-001",
                          verdict=Verdict.PASS, witness="STK-OPS",
                          description="FAT result for TC-PER-001"),
        VerificationEvent(id="VE-INT-001-FAT", test_case_id="TC-INT-001",
                          verdict=Verdict.PASS, witness="STK-OPS",
                          description="FAT result for TC-INT-001"),
        VerificationEvent(id="VE-SAF-001-FAT", test_case_id="TC-SAF-001",
                          verdict=Verdict.PASS, witness="STK-SAFETY",
                          description="FAT result for TC-SAF-001"),
        VerificationEvent(id="VE-SAF-002-FAT", test_case_id="TC-SAF-002",
                          verdict=Verdict.PASS, witness="STK-SAFETY",
                          description="FAT result for TC-SAF-002"),
        VerificationEvent(id="VE-SEC-001-FAT", test_case_id="TC-SEC-001",
                          verdict=Verdict.WAIVED, witness="STK-OPS",
                          description="FAT for TC-SEC-001 — pen-test scheduled at SAT"),
        VerificationEvent(id="VE-FUN-003-FAT", test_case_id="TC-FUN-003",
                          verdict=Verdict.PASS, witness="STK-OPS",
                          description="FAT result for TC-FUN-003"),
        ConfigurationItem(id="CI-PLC-MAIN", ci_type=CIType.SOFTWARE,
                          baseline="B1", revision="0.1.0",
                          description="Cell main PLC program baseline"),
        ConfigurationItem(id="CI-HMI", ci_type=CIType.SOFTWARE,
                          baseline="B1", revision="0.1.0",
                          description="HMI baseline"),
    ]

    return elements


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    store = DEMStore(OUT)
    store.init_layout()
    elements = build()
    for e in elements:
        store.write(e)
    print(f"wrote {len(elements)} elements to {OUT}")


if __name__ == "__main__":
    main()
