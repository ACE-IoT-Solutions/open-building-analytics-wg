Unreviewed draft. Figures and claims are not yet sourced. See docs/plans/02-rule-catalog.md C8 and C10.



# **A Granular Analysis of Fault Detection and Diagnostics for Water-Side HVAC Systems: Data Requirements and Brick Schema Integration**

## **Section 1: An Introduction to Water-Side System Diagnostics**

### **1.1. The Anatomy of Water-Side Systems**

Water-side systems form the hydronic backbone of large commercial Heating, Ventilation, and Air Conditioning (HVAC) installations, responsible for the large-scale generation and transport of thermal energy. These systems are typically organized into three primary, interconnected loops: the Chilled Water Loop, the Condenser Water Loop, and the Hot Water Loop. Understanding the function and interplay of these loops is fundamental to diagnosing operational faults.

* **The Chilled Water Loop:** This is a closed loop responsible for delivering cooling to the building's air-side systems. A central chiller plant cools water, typically to a range of 35°F to 45°F (1.7°C to 7.2°C). Chilled water pumps then circulate this water to cooling coils located in Air Handling Units (AHUs) and other terminal units throughout the building. As air passes over these coils, heat is transferred from the air to the water, cooling the air and warming the water. This warmer water then returns to the chiller to be cooled again, completing the cycle.1  
* **The Condenser Water Loop:** This loop is essential for heat rejection from the chiller. The chiller's refrigeration cycle works by absorbing heat from the chilled water loop and transferring it to a refrigerant. This heat must then be expelled from the building. In a water-cooled chiller, the condenser water loop circulates water between the chiller's condenser and a cooling tower. The water absorbs heat from the hot, high-pressure refrigerant gas in the condenser, causing the refrigerant to condense back into a liquid. This now-hot condenser water is pumped to the cooling tower, where the heat is rejected to the atmosphere primarily through evaporation.1  
* **The Hot Water Loop:** This closed loop provides heating to the building. A central boiler plant heats water, which is then circulated by hot water pumps to heating coils in AHUs or to perimeter radiators. The hot water transfers its heat to the building spaces, cools down, and returns to the boiler to be reheated.3

The primary equipment populating these loops includes chillers, boilers, pumps, cooling towers, and heat exchangers. Chillers and boilers are the sources of thermal energy modification, pumps provide the motive force for circulation, cooling towers serve as the ultimate heat sink for the refrigeration cycle, and heat exchangers facilitate thermal transfer between different loops or systems, such as in a water-side economizer application.1

A critical concept in diagnosing these systems is their profound interconnectedness. The loops do not operate in isolation; they form a thermal chain of dependency. For instance, the performance of the chiller is directly dependent on the temperature of the water supplied by the cooling tower. A fault in the condenser water loop, such as a degraded cooling tower fan, will inevitably manifest as a performance degradation in the chilled water loop, causing the chiller to work harder and consume more energy to meet its cooling load. This "ripple effect" means that a holistic, system-level diagnostic approach is necessary. Treating each piece of equipment as an isolated island can lead to misdiagnosis, where symptoms are addressed while the root cause remains hidden.3

### **1.2. Principles of Automated Fault Detection and Diagnostics (FDD)**

Automated Fault Detection and Diagnostics (FDD) is a class of technology and methodology concerned with automating the process of identifying operational problems (faults) in physical systems and diagnosing their root causes.6 In the context of commercial buildings, FDD is a critical tool for mitigating the substantial energy waste—estimated to be between 15% and 30%—that results from undetected equipment malfunctions, sensor errors, and operational inefficiencies.6 Modern FDD tools leverage data from Building Automation Systems (BAS), meters, and other sensors to continuously analyze system performance against an expected baseline, flagging deviations that indicate a fault.6

FDD methodologies can be broadly categorized based on the source of knowledge used to define "normal" operation:

* **Model-Based Methods:** These methods rely on a mathematical model of the system, derived from either physical first principles or statistical regression. The model runs in parallel with the real system, and the difference between the model's predicted output and the actual measured output (the "residual") is monitored. Significant residuals indicate a fault. The pattern of residuals across different variables can then be used for diagnosis.10  
* **Rule-Based Methods:** This approach uses a library of explicit, expert-defined rules to identify faults. These are often expressed as a series of logical statements (e.g., IF-THEN-ELSE) that encode the knowledge of experienced facility engineers. For example, a rule might state that if a cooling coil valve is commanded fully open but the supply air temperature is still above its setpoint, a fault is likely present.3  
* **Data-Driven (Process History-Based) Methods:** These methods have become the most prevalent due to their flexibility and reduced need for complex physical modeling. They use machine learning algorithms to learn the patterns of normal operation directly from large sets of historical data. Once trained, these models can identify new operational data that deviates from the learned patterns, flagging it as anomalous or faulty.9

A key distinction in FDD is between "hard faults" and "soft faults." Hard faults represent a complete and obvious failure of a component, such as a seized motor, which typically triggers immediate alarms and is easy to detect. Soft faults, conversely, are gradual degradations in performance that do not cause an outright failure but lead to increased energy consumption, reduced equipment lifespan, and potential comfort issues. Examples include refrigerant undercharge, heat exchanger fouling, or sensor drift. Because they are often invisible to traditional alarm systems and human operators, soft faults can persist for long periods, silently wasting significant amounts of energy. This report focuses primarily on the detection and diagnosis of these insidious and costly soft faults.17

## **Section 2: The Water-Side Fault & Diagnostics Matrix**

### **2.1. Introduction to the Matrix**

The centerpiece of this report is the **Water-Side Fault & Diagnostics Matrix** presented in the following section. This matrix is designed as a comprehensive and practical reference for building systems data scientists, controls engineers, and advanced facility managers. Its purpose is to consolidate the critical information required to implement a robust, data-driven FDD program for water-side HVAC systems. It systematically maps specific, detectable equipment faults to the data streams required for their diagnosis and aligns them with a standardized semantic model, the Brick Schema.

The matrix is structured to provide a clear pathway from fault identification to data requirements and semantic modeling. Each column serves a specific purpose in the FDD workflow:

* **Equipment Type:** Specifies the general class of water-side equipment.  
* **Specific Fault:** Provides the common industry term for the operational fault.  
* **Fault Description & Key Symptoms:** Offers a technical explanation of the fault's physical nature and its primary observable effects on system operation. This context is crucial for understanding the diagnostic logic.  
* **Required Time-Series Data (Points):** Lists the specific sensor measurements (or "points") that must be collected over time to detect and diagnose the fault. This is the raw input for any FDD algorithm.  
* **Required Metadata (Static Properties):** Details the static, non-time-series information about the equipment (e.g., design specifications, nameplate data) that provides essential context for the FDD algorithms. Without this metadata, interpreting the time-series data is often impossible.  
* **Brick Schema Mapping (Equipment & Points):** Provides the corresponding standardized class from the Brick Schema for the equipment and each required data point. This is the key to creating scalable, portable FDD applications.  
* **Fault Criticality (Operational Risk):** Assesses the potential severity of the fault in terms of its risk to equipment health, system reliability, and operational continuity. This aids in prioritizing corrective actions.  
* **Primary Economic Impact:** Identifies the main financial consequence of allowing the fault to persist, such as energy waste, accelerated equipment degradation, or potential for costly downtime. This helps in building the business case for FDD implementation and maintenance actions.

By integrating these diverse pieces of information into a single, structured reference, the matrix aims to significantly accelerate the development, deployment, and validation of automated FDD solutions for water-side systems.

### **2.2. The Water-Side Fault & Diagnostics Matrix**

| Equipment Type | Specific Fault | Fault Description & Key Symptoms | Required Time-Series Data (Points) | Required Metadata (Static Properties) | Brick Schema Mapping (Equipment & Points) | Fault Criticality (Operational Risk) | Primary Economic Impact |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| **Chiller** | **Condenser Fouling** | An insulating layer of mineral scale, biofilm, or other deposits forms on the condenser tube surfaces, impeding heat transfer from the refrigerant to the condenser water. Symptoms include increased condenser refrigerant pressure, elevated chiller lift, and reduced energy efficiency (kW/ton).4 | Condenser Entering Water Temperature Condenser Leaving Water Temperature Condenser Refrigerant Pressure (or Saturated Temp.) Evaporator Refrigerant Pressure (or Saturated Temp.) Chiller Electrical Power/Energy Consumption Chilled Water Supply Temperature Chilled Water Return Temperature Chilled Water Flow Rate | Design Condenser Approach Temperature Design kW/ton or COP Chiller Tonnage Condenser Tube Material Water Treatment Log | **Equipment:** brick:Chiller **Points:** brick:Condenser\_Entering\_Water\_Temperature\_Sensor brick:Condenser\_Leaving\_Water\_Temperature\_Sensor brick:Condenser\_Refrigerant\_Pressure\_Sensor brick:Evaporator\_Refrigerant\_Pressure\_Sensor brick:Power\_Sensor brick:Chilled\_Water\_Supply\_Temperature\_Sensor brick:Chilled\_Water\_Return\_Temperature\_Sensor brick:Chilled\_Water\_Flow\_Sensor | High | Energy Waste, Equipment Damage |
| **Chiller** | **Reduced Condenser Water Flow** | Insufficient water flow through the condenser, often due to pump issues, valve problems, or clogged strainers. This reduces the rate of heat rejection, causing high condenser pressure and poor efficiency. Symptoms are similar to condenser fouling.17 | Condenser Water Flow Rate Condenser Entering Water Temperature Condenser Leaving Water Temperature Condenser Refrigerant Pressure (or Saturated Temp.) Chiller Electrical Power/Energy Consumption Condenser Pump Speed/Status | Design Condenser Water Flow Rate Design Condenser Water ΔT Pump Curve Data | **Equipment:** brick:Chiller, brick:Condenser\_Water\_Pump **Points:** brick:Condenser\_Water\_Flow\_Sensor brick:Condenser\_Entering\_Water\_Temperature\_Sensor brick:Condenser\_Leaving\_Water\_Temperature\_Sensor brick:Condenser\_Refrigerant\_Pressure\_Sensor brick:Power\_Sensor brick:Speed\_Sensor or brick:On\_Off\_Status | High | Energy Waste, Equipment Damage |
| **Chiller** | **Reduced Evaporator Water Flow** | Insufficient chilled water flow through the evaporator, reducing cooling capacity and potentially leading to freeze-up conditions and safety lockouts. Symptoms include a large chilled water temperature difference (ΔT) and difficulty meeting load.17 | Chilled Water Flow Rate Chilled Water Supply Temperature Chilled Water Return Temperature Evaporator Refrigerant Pressure (or Saturated Temp.) Chilled Water Pump Speed/Status | Design Evaporator Water Flow Rate Design Evaporator Water ΔT Low Temperature Cutout Setpoint | **Equipment:** brick:Chiller, brick:Chilled\_Water\_Pump **Points:** brick:Chilled\_Water\_Flow\_Sensor brick:Chilled\_Water\_Supply\_Temperature\_Sensor brick:Chilled\_Water\_Return\_Temperature\_Sensor brick:Evaporator\_Refrigerant\_Pressure\_Sensor brick:Speed\_Sensor or brick:On\_Off\_Status | High | Comfort Issues, Equipment Damage |
| **Chiller** | **Refrigerant Leak (Undercharge)** | Loss of refrigerant from the system. Symptoms include low suction (evaporator) pressure, low discharge (condenser) pressure, low subcooling at the condenser outlet, and reduced cooling capacity.17 | Evaporator Refrigerant Pressure (or Saturated Temp.) Condenser Refrigerant Pressure (or Saturated Temp.) Liquid Line Refrigerant Temperature Compressor Power/Current Draw Cooling Load (Calculated) | Refrigerant Type Design Subcooling Temperature | **Equipment:** brick:Chiller **Points:** brick:Evaporator\_Refrigerant\_Pressure\_Sensor brick:Condenser\_Refrigerant\_Pressure\_Sensor brick:Liquid\_Refrigerant\_Temperature\_Sensor brick:Current\_Sensor or brick:Power\_Sensor | High | Energy Waste, Equipment Damage |
| **Chiller** | **Non-Condensable Gas in Refrigerant** | Presence of air or other non-condensable gases in the refrigerant circuit, which accumulate in the condenser and impede heat transfer. Symptoms include high condenser pressure and high subcooling.17 | Condenser Refrigerant Pressure (or Saturated Temp.) Liquid Line Refrigerant Temperature Condenser Leaving Water Temperature Cooling Load (Calculated) | Refrigerant Type Design Subcooling Temperature | **Equipment:** brick:Chiller **Points:** brick:Condenser\_Refrigerant\_Pressure\_Sensor brick:Liquid\_Refrigerant\_Temperature\_Sensor brick:Condenser\_Leaving\_Water\_Temperature\_Sensor | Medium | Energy Waste |
| **Pump** | **Cavitation** | Formation and collapse of vapor bubbles at the pump inlet due to low pressure. Symptoms include loud, gravel-like noise, high vibration, and fluctuating flow and pressure. Causes severe erosion of the impeller and pump housing.22 | Pump Vibration Sensor Data (High Frequency) Pump Discharge Pressure Pump Flow Rate Pump Power/Current Draw Suction-Side Water Temperature | Pump Net Positive Suction Head Required (NPSHr) System Net Positive Suction Head Available (NPSHa) Design | **Equipment:** brick:Pump (e.g., brick:Chilled\_Water\_Pump) **Points:** brick:Vibration\_Sensor brick:Discharge\_Water\_Pressure\_Sensor brick:Water\_Flow\_Sensor brick:Power\_Sensor brick:Entering\_Water\_Temperature\_Sensor | High | Equipment Damage, System Failure |
| **Pump** | **Leaky Seals** | Failure of the mechanical seal that prevents water from leaking along the pump shaft. Symptoms include visible dripping or pooling of water around the pump. Can lead to bearing failure if water enters the motor housing.22 | Visual Inspection (or Leak Detector Sensor) Pump Motor Bearing Temperature Pump Run Hours | Seal Material Type Last Service Date | **Equipment:** brick:Pump **Points:** brick:Leak\_Sensor brick:Bearing\_Temperature\_Sensor brick:Run\_Time\_Sensor | Medium | Water Damage, Equipment Damage |
| **Pump** | **Vibration / Imbalance** | Excessive vibration caused by a bent shaft, unbalanced rotor, or worn bearings. Can lead to premature failure of bearings, seals, and couplings.23 | Pump Vibration Sensor Data (Low Frequency) Pump Motor Bearing Temperature | Last Alignment Date Bearing Type | **Equipment:** brick:Pump **Points:** brick:Vibration\_Sensor brick:Bearing\_Temperature\_Sensor | Medium | Equipment Damage |
| **Boiler** | **Short Cycling** | Boiler fires for a very short duration, shuts off, and then restarts in rapid succession. Caused by oversizing, low system flow, or improper control settings. Leads to extreme inefficiency and mechanical wear.25 | Boiler On/Off Status Boiler Run Time Hot Water Supply Temperature Hot Water Return Temperature | Boiler Minimum Run Time Setting Boiler Capacity (BTU/hr) System Design Load | **Equipment:** brick:Boiler **Points:** brick:On\_Off\_Status brick:Run\_Time\_Sensor brick:Supply\_Hot\_Water\_Temperature\_Sensor brick:Return\_Hot\_Water\_Temperature\_Sensor | High | Energy Waste, Equipment Damage |
| **Boiler** | **Kettling (Scale Buildup)** | A loud rumbling or banging noise caused by mineral scale buildup on the heat exchanger surface. The scale creates hotspots that cause water to flash into steam, which then collapses. Reduces efficiency and can damage the heat exchanger.27 | Hot Water Supply Temperature Boiler On/Off Status Acoustic Sensor Data (Noise Pattern) | Water Hardness Data Heat Exchanger Material Last Descaling Date | **Equipment:** brick:Boiler **Points:** brick:Supply\_Hot\_Water\_Temperature\_Sensor brick:On\_Off\_Status (Acoustic sensor not a standard Brick class) | Medium | Energy Waste, Equipment Damage |
| **Cooling Tower** | **Fan Failure / Degradation** | Mechanical or electrical failure of the fan motor, or degradation of fan performance (e.g., blade damage, belt slippage). Results in reduced airflow across the tower fill, leading to higher condenser water temperatures.11 | Fan Motor Power/Current Draw Fan Speed (if VFD) Fan Vibration Cooling Tower Leaving Water Temperature Wet Bulb Temperature | Fan Motor Nameplate Amps Fan Design RPM Belt Type and Tension Specs | **Equipment:** brick:Cooling\_Tower, brick:Fan **Points:** brick:Power\_Sensor or brick:Current\_Sensor brick:Speed\_Sensor brick:Vibration\_Sensor brick:Leaving\_Water\_Temperature\_Sensor brick:Wet\_Bulb\_Temperature\_Sensor | High | Energy Waste (Chiller), System Shutdown |
| **Cooling Tower** | **Fill Fouling / Scaling** | Buildup of scale, algae, or debris on the tower fill media. This obstructs airflow and water distribution, reducing the evaporative cooling effect. Symptoms include a high approach temperature (Leaving Water Temp \- Wet Bulb Temp).11 | Cooling Tower Leaving Water Temperature Cooling Tower Entering Water Temperature Wet Bulb Temperature Condenser Water Flow Rate | Design Approach Temperature Fill Material Type Water Treatment Log | **Equipment:** brick:Cooling\_Tower **Points:** brick:Leaving\_Water\_Temperature\_Sensor brick:Entering\_Water\_Temperature\_Sensor brick:Wet\_Bulb\_Temperature\_Sensor brick:Condenser\_Water\_Flow\_Sensor | Medium | Energy Waste (Chiller) |
| **Heat Exchanger** | **Fouling / Scaling** | Accumulation of deposits on heat transfer surfaces, creating an insulating layer that reduces thermal performance. Symptoms include a reduced heat transfer coefficient and an increased pressure drop across the exchanger.30 | Hot Side Inlet Temperature Hot Side Outlet Temperature Cold Side Inlet Temperature Cold Side Outlet Temperature Hot Side Flow Rate Cold Side Flow Rate Pressure Drop (Hot & Cold Sides) | Design Overall Heat Transfer Coefficient (U-value) Design Pressure Drop Plate/Tube Material Fluid Chemistry | **Equipment:** brick:Heat\_Exchanger **Points:** brick:Entering\_Water\_Temperature\_Sensor (x2) brick:Leaving\_Water\_Temperature\_Sensor (x2) brick:Water\_Flow\_Sensor (x2) brick:Differential\_Pressure\_Sensor (x2) | Medium | Energy Waste, Process Inefficiency |

## **Section 3: Interpreting the Diagnostic Matrix: From Data to Diagnosis**

The matrix presented in Section 2 serves as a comprehensive catalog of faults and their associated data requirements. However, its true utility is realized when the raw data is transformed into diagnostic insights. This section provides an interpretive layer, explaining the underlying physical principles and analytical logic used to move from sensor readings to a confident fault diagnosis. The core principle is recognizing that a fault is a deviation from expected behavior; therefore, diagnosis involves comparing measured performance against a baseline of what the performance *should* be under the current operating conditions.

### **3.1. Chiller Fault Signatures**

Chillers are complex thermodynamic machines, and their faults often manifest as subtle shifts in temperature, pressure, and energy consumption. Automated FDD relies on calculating key performance indicators (KPIs) in real-time to detect these shifts.

**Condenser Fouling:** This is one of the most common and costly chiller faults. The diagnostic logic centers on quantifying the degradation of heat transfer in the condenser. Two primary KPIs are used:

1. **Condenser Approach Temperature:** This is the difference between the refrigerant's saturated condensing temperature (derived from condenser pressure) and the temperature of the water leaving the condenser ($T\_{approach} \= T\_{ref\\\_cond\\\_sat} \- T\_{cond\\\_w\\\_out}$). In a clean, properly functioning chiller, this value should be low and relatively stable (e.g., 1-3°F). As fouling builds up, it insulates the tubes, forcing the refrigerant to a higher temperature and pressure to reject the same amount of heat. An FDD system will track this value over weeks and months; a steady upward trend is a clear signature of fouling.17  
2. **Chiller Lift:** This is the pressure difference the compressor must work against, calculated as the difference between condenser pressure and evaporator pressure ($Lift \= P\_{cond} \- P\_{evap}$). Fouling increases condenser pressure, thereby increasing lift. An FDD algorithm compares the measured lift to a model-predicted lift for the current cooling load and condenser water temperature. A consistently higher-than-expected lift points directly to a problem on the heat rejection side of the chiller, with fouling being a primary suspect.17

**Refrigerant Leak (Undercharge):** A lack of sufficient refrigerant starves the evaporator and reduces the system's ability to absorb heat. The diagnostic signature is a combination of symptoms. FDD systems look for a confluence of indicators such as consistently low evaporator (suction) pressure, reduced power draw by the compressor (as there is less refrigerant mass to compress), and, most critically, low subcooling. Subcooling is the difference between the saturated condensing temperature and the liquid refrigerant temperature leaving the condenser. Insufficient refrigerant means there is not enough liquid to "stack up" in the condenser to cool below its saturation point, leading to low or zero subcooling. A rule-based FDD might flag a fault when cooling capacity is below expected levels while subcooling is near zero.17

### **3.2. Pump Fault Signatures**

Pump faults are often mechanical in nature and can lead to rapid, catastrophic failure if not addressed.

**Cavitation:** This destructive phenomenon is a primary target for pump FDD. While the symptoms include a drop in performance (reduced flow and pressure), the most reliable automated detection method is through vibration analysis. Cavitation generates a distinct high-frequency vibration and acoustic signature as vapor bubbles violently collapse against the impeller. An FDD system equipped with accelerometers or acoustic sensors can be trained to recognize this specific signature. The algorithm would look for high-amplitude energy in specific frequency bands that are characteristic of cavitation noise, distinguishing it from normal operational vibration. The economic consequences are severe, as cavitation can erode an impeller in a short period, requiring costly repairs and significant downtime.22

### **3.3. Boiler Fault Signatures**

Boiler faults often relate to combustion, water flow, and control stability. Short cycling is a particularly damaging operational fault that is well-suited for automated detection.

**Short Cycling:** This fault is defined by a boiler turning on and off in rapid succession, failing to complete a normal, sustained run cycle. The primary cause is often a boiler that is significantly oversized for the building's actual heating load.25 An FDD algorithm detects this by analyzing the time-series data from the boiler's on/off status point. The logic is straightforward:

1. Log the timestamp of every state change (ON to OFF, OFF to ON).  
2. Calculate the duration of each "ON" period (run time) and each "OFF" period (idle time).  
3. Count the number of cycles (an ON/OFF pair) within a rolling time window (e.g., one hour).  
   A fault is flagged if the number of cycles per hour exceeds a threshold (e.g., \> 6 cycles/hour) and the average run time is below a minimum threshold (e.g., \< 8-10 minutes).25 The economic impact is twofold: first, the repeated pre-purge and post-purge cycles vent large amounts of residual heat, drastically reducing efficiency by 15-50% or more. Second, the constant starting and stopping places immense mechanical stress on components like igniters, gas valves, and fans, leading to premature failure.25

### **3.4. System-Level Diagnostics and the Ripple Effect**

Effective FDD requires moving beyond single-equipment analysis to a system-level perspective that understands the causal relationships between components. Without this context, an FDD tool can generate a confusing cascade of alarms that obscure the single root cause. The interconnected nature of water-side systems makes this particularly important.

Consider a case study of a failing cooling tower fan motor:

1. **Root Cause:** The fan motor on a cooling tower begins to fail, causing its speed to drop and reducing airflow across the tower's fill. This is the initiating fault. The FDD system might first detect this via a lower-than-expected motor current draw or, if available, a speed sensor reading below its command.  
2. **Immediate Symptom:** With less air to facilitate evaporation, the cooling tower's ability to reject heat is compromised. The temperature of the condenser water leaving the tower ($T\_{cw,out}$) begins to rise above its design setpoint or its expected value based on the ambient wet-bulb temperature. An FDD rule monitoring the tower's approach temperature ($T\_{cw,out}$ \- $T\_{wet-bulb}$) would detect this anomaly.  
3. **Ripple Effect 1 (Chiller):** The chiller plant now receives this warmer condenser water. To continue rejecting the same amount of heat from the building, the chiller's compressor must work harder to raise the refrigerant pressure and temperature to a higher level. This results in a detectable increase in the chiller's lift and a corresponding increase in its electrical power consumption (kW/ton). An FDD algorithm focused solely on the chiller would now flag a "Chiller Inefficiency" fault.  
4. **Ripple Effect 2 (Terminal Units):** If the chiller is unable to compensate fully for the hot condenser water, the temperature of the chilled water it supplies to the building may begin to rise.  
5. **Ripple Effect 3 (AHUs/VAVs):** Air Handling Units and VAV boxes throughout the building, receiving this warmer chilled water, will struggle to meet their cooling demands. Their control systems will command their cooling coil valves to open 100%, but they will still be unable to achieve their supply air temperature setpoints. An FDD system monitoring the terminal units would now generate dozens or hundreds of "Unable to Meet Cooling Setpoint" faults.

Without a system model, the operator is faced with three distinct sets of alarms: a cooling tower fault, a chiller fault, and numerous terminal unit faults. This can lead to confusion and wasted effort investigating downstream symptoms. A sophisticated FDD platform, however, leverages the topological relationships (e.g., Cooling\_Tower feeds Chiller, Chiller feeds AHU) to understand this causal chain. It can correlate the multiple alarms and diagnose that the root cause is the cooling tower fan, suppressing the downstream chiller and terminal unit alarms and presenting the operator with a single, actionable insight: "Inspect Cooling Tower Fan 1." This demonstrates the power of moving from isolated data monitoring to integrated system diagnostics.3

## **Section 4: Semantic Integration with Brick Schema**

### **4.1. The Value Proposition of Semantic Metadata for FDD**

The diagnostic logic described in the previous section relies on having access to the correct data streams and understanding their relationships. In practice, this is a major bottleneck for deploying FDD at scale. Building Management Systems (BMS) across different buildings—and even within a single building—often use inconsistent, non-standard, and cryptic naming conventions for their data points. An FDD algorithm written to look for a point named CH-1\_CWRT in one building will fail in another where the same sensor is named Chiller1.CndWtr.Rtn.Temp. This lack of standardization forces developers to manually map data points for every new deployment, a process that is time-consuming, error-prone, and economically unscalable.

This is the problem that semantic metadata schemas, specifically the Brick Schema, are designed to solve. Brick provides a standardized, open-source "language" or ontology for describing the physical, logical, and virtual assets in a building and the relationships between them.38 By representing a building's metadata as a Brick model, we decouple FDD applications from the proprietary naming conventions of the underlying control systems.40

The value proposition is profound: an FDD algorithm can be written *once* to operate on the standardized Brick classes and relationships. This single algorithm can then be deployed across an entire portfolio of buildings, regardless of the BMS vendor or local naming conventions, as long as each building has a corresponding Brick model. This enables true portability and scalability for building analytics, transforming FDD from a series of bespoke consulting projects into a repeatable, software-driven solution.

### **4.2. Modeling Water-Side Systems in Brick**

A Brick model is a graph of entities and their relationships, typically represented in a format like Turtle (TTL). The entities are the "things" in the building (equipment, sensors, rooms), and the relationships describe how they are connected. The following examples illustrate how to model the water-side equipment from the matrix.

Example 1: Modeling a Chiller and its Associated Points  
This snippet defines a chiller (:chiller1) and associates it with the key sensor points needed for FDD. Each point is given a specific type from the Brick ontology and, where applicable, a unit of measure from the QUDT ontology. The brick:hasPoint relationship links the equipment to its sensors.45

Code snippet

@prefix brick: \<https://brickschema.org/schema/Brick\#\>.  
@prefix unit: \<http://qudt.org/vocab/unit/\>.  
@prefix : \<urn:my-bldg\#\>.

:chiller1 a brick:Chiller ;  
    brick:hasPoint :chiller1\_power,   
                   :chiller1\_chwst,   
                   :chiller1\_chwet,   
                   :chiller1\_cwst,   
                   :chiller1\_cwet.

:chiller1\_power a brick:Power\_Sensor ;  
    brick:hasUnit unit:KW.

:chiller1\_chwst a brick:Chilled\_Water\_Supply\_Temperature\_Sensor ;  
    brick:hasUnit unit:DEG\_F.

:chiller1\_chwet a brick:Chilled\_Water\_Return\_Temperature\_Sensor ;  
    brick:hasUnit unit:DEG\_F.

:chiller1\_cwst a brick:Condenser\_Water\_Supply\_Temperature\_Sensor ;  
    brick:hasUnit unit:DEG\_F.

:chiller1\_cwet a brick:Condenser\_Water\_Return\_Temperature\_Sensor ;  
    brick:hasUnit unit:DEG\_F.

This model uses classes identified in the research, such as brick:Chiller and brick:Power\_Sensor.47

Example 2: Modeling System Topology with feeds and isPartOf  
To enable the system-level diagnostics discussed in Section 3.4, the model must capture both the physical flow of media (e.g., water) and the logical grouping of equipment into systems. The brick:feeds relationship denotes a directional flow from one piece of equipment to another, while the brick:isPartOf relationship (the inverse of brick:hasPart) assigns equipment to a logical system collection.49

Code snippet

@prefix brick: \<https://brickschema.org/schema/Brick\#\>.  
@prefix : \<urn:my-bldg\#\>.

\# Define a logical Chilled Water System  
:cws a brick:Chilled\_Water\_System.

\# Define equipment and assign them to the system  
:chiller1 a brick:Chiller ;  
    brick:isPartOf :cws.

:chwp1 a brick:Chilled\_Water\_Pump ;  
    brick:isPartOf :cws.

:ahu1\_cc a brick:Cooling\_Coil ;  
    brick:isPartOf :cws.

\# Define the physical flow topology  
:chiller1 brick:feeds :chwp1.  
:chwp1 brick:feeds :ahu1\_cc.

This model explicitly states that :chiller1 supplies water to :chwp1, which in turn supplies water to the cooling coil :ahu1\_cc. All three components are logically grouped within the :cws (Chilled Water System).50 This structure allows an FDD application to trace the path of causality from a fault source to its downstream symptoms.

### **4.3. Querying for FDD with SPARQL**

With a building represented as a Brick graph, FDD applications can use the SPARQL Protocol and RDF Query Language to automatically discover the data they need. SPARQL allows applications to ask questions of the model, such as "Find all the sensors of a certain type that are related to a certain piece of equipment."

**Example Query:** "Find all chillers in the building, and for each one, retrieve its power sensor, condenser leaving water temperature sensor, and condenser refrigerant pressure sensor." This query gathers the exact data points needed to calculate the condenser approach temperature for every chiller modeled in Brick.

Code snippet

PREFIX brick: \<https://brickschema.org/schema/Brick\#\>

SELECT?chiller?power\_sensor?cond\_lwt\_sensor?cond\_r\_press\_sensor  
WHERE {  
   ?chiller a brick:Chiller.

   ?power\_sensor a brick:Power\_Sensor ;  
                  brick:isPointOf?chiller.

   ?cond\_lwt\_sensor a brick:Condenser\_Leaving\_Water\_Temperature\_Sensor ;  
                     brick:isPointOf?chiller.  
      
   ?cond\_r\_press\_sensor a brick:Condenser\_Refrigerant\_Pressure\_Sensor ;  
                         brick:isPointOf?chiller.  
}

When executed against a Brick model, this query returns a table where each row corresponds to a chiller and contains the identifiers for the required sensors. The FDD application can then use these identifiers to fetch the actual time-series data from the underlying database. This single, generic query works on any Brick-compliant building, demonstrating the power of semantic modeling to automate data discovery and enable portable analytics.42

## **Section 5: Fault Prioritization and Impact Analysis**

### **5.1. A Framework for Fault Prioritization**

The detection of a fault is only the first step; for facility management teams with limited resources, prioritizing which faults to address first is a critical operational challenge. Not all faults are created equal in their severity or impact. By synthesizing the Fault Criticality and Primary Economic Impact data from the matrix, a strategic framework can be developed to guide decision-making. A 2x2 matrix provides a clear method for categorizing and prioritizing faults:

* **Quadrant 1: Urgent Action (High Criticality, High Economic Impact):** Faults in this category pose an immediate threat to equipment integrity or system operation and are also responsible for significant ongoing financial losses. These are the highest priority for immediate corrective action.  
  * **Examples:** Severe **Pump Cavitation**, which can rapidly destroy an impeller, and continuous **Boiler Short Cycling**, which wastes enormous amounts of energy while causing extreme mechanical stress.  
* **Quadrant 2: Optimize (Low Criticality, High Economic Impact):** These are primarily "soft faults" that cause significant energy waste but do not pose an immediate risk of catastrophic failure. They represent the "low-hanging fruit" for operational savings and should be addressed as soon as resources are available.  
  * **Examples:** Minor to moderate **Chiller Condenser Fouling** or **Heat Exchanger Fouling**, which steadily increase energy consumption over time.  
* **Quadrant 3: Repair/Monitor (High Criticality, Low Economic Impact):** These faults threaten the health of specific components but may not have a large, immediate energy penalty. They require attention to prevent a more costly failure down the line.  
  * **Examples:** **Leaky Pump Seals**, which can lead to bearing and motor failure if water ingress occurs, or severe **Pump Vibration**, which indicates impending mechanical failure.  
* **Quadrant 4: Scheduled Maintenance (Low Criticality, Low Economic Impact):** These are minor issues or early-stage degradations that do not pose an immediate risk or have a major financial impact. They can typically be addressed during the next planned maintenance cycle.  
  * **Examples:** Very minor sensor drift or early indications of cooling tower fill fouling.

This framework allows facility managers to triage FDD alerts, focusing their attention and resources where they will have the greatest impact on both operational reliability and the bottom line.

### **5.2. Quantifying the Economic Impact**

The ultimate driver for investing in and acting upon FDD insights is economic. The financial consequences of ignoring water-side system faults are substantial and well-documented. By quantifying the cost of inaction, facility managers can build a compelling business case for proactive maintenance and system optimization.

* **Heat Exchanger and Chiller Fouling:** The economic toll of fouling is staggering. At a macroeconomic level, it is estimated to cost industrialized nations up to 0.25% of their GDP.53 At the facility level, the impact is direct and severe. Even a thin layer of scale (0.8mm) on condenser tubes can increase a chiller's energy consumption by nearly 10%.4 More advanced fouling can force a chiller to consume up to 30% more energy to provide the same amount of cooling.54 This translates directly to higher utility bills. Furthermore, the industry practice of oversizing heat exchangers by 30% or more to account for expected fouling represents a significant and often unnecessary capital expenditure that could be avoided with proper water treatment and online cleaning technologies.53  
* **Boiler Short Cycling:** This operational fault is a pure source of energy waste. Because boilers undergo purge cycles at startup and shutdown, a boiler that is constantly cycling on and off can see its efficiency plummet by 15% to 50% or more.26 During short cycles, these fixed heat losses from purging become a disproportionately large fraction of the total energy input. A U.S. Department of Energy analysis provides a stark example: replacing an oversized, short-cycling boiler with a right-sized unit that operates with longer, more efficient cycles could result in annual fuel savings of over $123,000 for a single facility.36 Beyond energy, the repeated mechanical stress accelerates wear on critical components, leading to increased maintenance costs and a shortened equipment lifespan.25  
* **Pump Cavitation:** While the energy impact of cavitation is notable due to reduced pump efficiency, its primary economic threat lies in equipment damage and operational disruption. The intense shockwaves from collapsing vapor bubbles physically erode the impeller and pump housing, leading to premature and catastrophic failure. For industrial facilities where pumps are critical to production processes, the cost of an unscheduled shutdown due to pump failure can be immense, far outweighing the cost of the pump itself. Proactive detection and mitigation of cavitation is therefore not just an energy efficiency measure, but a critical risk management strategy to ensure operational continuity.32

By translating technical fault diagnoses into clear financial terms, FDD systems empower building owners and operators to make informed, data-driven decisions that enhance reliability, reduce operational expenditures, and extend the life of their critical infrastructure. This connection between deep technical analysis and tangible business outcomes is the ultimate value of a comprehensive FDD strategy.

#### **Works cited**

1. Consider Water-Side Economizers | ENERGY STAR, accessed October 15, 2025, [https://www.energystar.gov/products/data\_center\_equipment/16-more-ways-cut-energy-waste-data-center/consider-water-side-economizers](https://www.energystar.gov/products/data_center_equipment/16-more-ways-cut-energy-waste-data-center/consider-water-side-economizers)  
2. Comprehensive Chilled-Water System Design \- Trane, accessed October 15, 2025, [https://www.trane.com/content/dam/Trane/Commercial/global/learning-center/engineers-newsletters/APP-PRC006A-EN\_02252021.pdf](https://www.trane.com/content/dam/Trane/Commercial/global/learning-center/engineers-newsletters/APP-PRC006A-EN_02252021.pdf)  
3. Understanding How Fault Detection And Diagnostics (FDD) Tool ..., accessed October 15, 2025, [https://www.facilitiesnet.com/buildingautomation/tip/Understanding-How-Fault-Detection-And-Diagnostics-FDD-Tool-Works--29830](https://www.facilitiesnet.com/buildingautomation/tip/Understanding-How-Fault-Detection-And-Diagnostics-FDD-Tool-Works--29830)  
4. Air Conditioning System Water-side Systems/Equipment \- HK EE NET, accessed October 15, 2025, [https://ee.emsd.gov.hk/english/air/air\_technology/air\_tech\_water.html](https://ee.emsd.gov.hk/english/air/air_technology/air_tech_water.html)  
5. A model‐based fault detection and diagnosis strategy for HVAC systems \- ResearchGate, accessed October 15, 2025, [https://www.researchgate.net/publication/229787332\_A\_model-based\_fault\_detection\_and\_diagnosis\_strategy\_for\_HVAC\_systems](https://www.researchgate.net/publication/229787332_A_model-based_fault_detection_and_diagnosis_strategy_for_HVAC_systems)  
6. Technology Basics: Fault Detection & Diagnostics \- Product Evaluation Hub, accessed October 15, 2025, [https://energyproductevaluations.org/technology-basics-fault-detection-diagnostics/](https://energyproductevaluations.org/technology-basics-fault-detection-diagnostics/)  
7. Detecting Soft Faults in Heat Pumps \- DROPS, accessed October 15, 2025, [https://drops.dagstuhl.de/storage/01oasics/oasics-vol125-dx2024/OASIcs.DX.2024.22/OASIcs.DX.2024.22.pdf](https://drops.dagstuhl.de/storage/01oasics/oasics-vol125-dx2024/OASIcs.DX.2024.22/OASIcs.DX.2024.22.pdf)  
8. Improving the training efficiency of automated fault detection and diagnosis for central chilled water plants by transfer learni \- IBPSA Publications, accessed October 15, 2025, [https://publications.ibpsa.org/proceedings/bs/2021/papers/bs2021\_30357.pdf](https://publications.ibpsa.org/proceedings/bs/2021/papers/bs2021_30357.pdf)  
9. Complete Guide to Fault Detection & Diagnostics (FDD) \- Xempla, accessed October 15, 2025, [https://www.xempla.io/forever-forward/articles/complete-guide-to-fault-detection-and-diagnostics](https://www.xempla.io/forever-forward/articles/complete-guide-to-fault-detection-and-diagnostics)  
10. Model-based fault detection and diagnosis for centrifugal chillers ..., accessed October 15, 2025, [https://www.researchgate.net/publication/310453625\_Model-based\_fault\_detection\_and\_diagnosis\_for\_centrifugal\_chillers](https://www.researchgate.net/publication/310453625_Model-based_fault_detection_and_diagnosis_for_centrifugal_chillers)  
11. Model-Based Fault Detection and Diagnosis for Cooling Towers | Request PDF \- ResearchGate, accessed October 15, 2025, [https://www.researchgate.net/publication/246843873\_Model-Based\_Fault\_Detection\_and\_Diagnosis\_for\_Cooling\_Towers](https://www.researchgate.net/publication/246843873_Model-Based_Fault_Detection_and_Diagnosis_for_Cooling_Towers)  
12. Industry-Leading Fault Detection Solutions | BuildingLogiX, accessed October 15, 2025, [https://buildinglogix.net/optimize-your-buildings-operations-with-fault-detection-diagnostics/](https://buildinglogix.net/optimize-your-buildings-operations-with-fault-detection-diagnostics/)  
13. Increasing transferability for automated fault detection and diagnosis in HVAC systems through a hybrid AI methodology, accessed October 15, 2025, [https://open-research-europe.ec.europa.eu/articles/5-91/pdf](https://open-research-europe.ec.europa.eu/articles/5-91/pdf)  
14. A Review of Fault Detection and Diagnostics Methods for Building Systems \- Sci-Hub, accessed October 15, 2025, [https://dacemirror.sci-hub.st/journal-article/5ddfad95dc045cbb7834f538fa9d7887/kim2017.pdf](https://dacemirror.sci-hub.st/journal-article/5ddfad95dc045cbb7834f538fa9d7887/kim2017.pdf)  
15. Fault Detection and Diagnosis Encyclopedia for Building Systems: A Systematic Review, accessed October 15, 2025, [https://www.mdpi.com/1996-1073/15/12/4366](https://www.mdpi.com/1996-1073/15/12/4366)  
16. AI in HVAC fault detection and diagnosis: A systematic review \- ResearchGate, accessed October 15, 2025, [https://www.researchgate.net/publication/378076614\_AI\_in\_HVAC\_Fault\_Detection\_and\_Diagnosis\_A\_Systematic\_Review](https://www.researchgate.net/publication/378076614_AI_in_HVAC_Fault_Detection_and_Diagnosis_A_Systematic_Review)  
17. A statistical fault detection and diagnosis method for centrifugal ..., accessed October 15, 2025, [https://www.researchgate.net/publication/257537565\_A\_statistical\_fault\_detection\_and\_diagnosis\_method\_for\_centrifugal\_chillers\_based\_on\_exponentially-weighted\_moving\_average\_control\_charts\_and\_support\_vector\_regression](https://www.researchgate.net/publication/257537565_A_statistical_fault_detection_and_diagnosis_method_for_centrifugal_chillers_based_on_exponentially-weighted_moving_average_control_charts_and_support_vector_regression)  
18. Air Conditioning Systems Fault Detection and Diagnosis-Based Sensing and Data-Driven Approaches \- MDPI, accessed October 15, 2025, [https://www.mdpi.com/1996-1073/16/12/4721](https://www.mdpi.com/1996-1073/16/12/4721)  
19. Understanding and Predicting Impacts of Fouling on Enhanced Condenser Tubes \- ashrae, accessed October 15, 2025, [https://www.ashrae.org/news/ashraejournal/understanding-and-predicting-impacts-of-fouling-on-enhanced-condenser-tubes](https://www.ashrae.org/news/ashraejournal/understanding-and-predicting-impacts-of-fouling-on-enhanced-condenser-tubes)  
20. Causal 1-D Convolutional Neural Networks Based Chiller Fault Detection and Diagnosis \- Pandarasamy Arjunan (Samy), accessed October 15, 2025, [https://www.samy101.com/assets/pdf/2022-buildsys-fdd-1dcnn.pdf](https://www.samy101.com/assets/pdf/2022-buildsys-fdd-1dcnn.pdf)  
21. Deep learning in fault detection and diagnosis of building HVAC systems: A systematic review with meta analysis \- DiVA portal, accessed October 15, 2025, [https://www.diva-portal.org/smash/get/diva2:1696831/FULLTEXT02.pdf](https://www.diva-portal.org/smash/get/diva2:1696831/FULLTEXT02.pdf)  
22. The 6 Common Commercial HVAC Pump Problems You Need to ..., accessed October 15, 2025, [https://yourpowerpro.com/common-commercial-hvac-pump-problems/](https://yourpowerpro.com/common-commercial-hvac-pump-problems/)  
23. Common HVAC Pump Problems and Solutions, accessed October 15, 2025, [https://acpowercomfort.com/common-hvac-pump-problems-solutions/](https://acpowercomfort.com/common-hvac-pump-problems-solutions/)  
24. Common HVAC Pump Problems and Their Solutions \- Tri-Tech Energy, accessed October 15, 2025, [https://www.tritechenergy.com/blog/commercial-hvac/common-hvac-pump-problems-solutions/](https://www.tritechenergy.com/blog/commercial-hvac/common-hvac-pump-problems-solutions/)  
25. Why is Your Boiler Short Cycling? Common Causes and How to Fix Them \- W.C. Rouse, accessed October 15, 2025, [https://www.wcrouse.com/blog/boiler-short-cycling/](https://www.wcrouse.com/blog/boiler-short-cycling/)  
26. Boiler Short Cycling And How You Fix It \- Rasmussen Mechanical Services, accessed October 15, 2025, [https://www.rasmech.com/blog/the-effects-of-boiler-short-cycling/](https://www.rasmech.com/blog/the-effects-of-boiler-short-cycling/)  
27. 10 common boiler problems and how to solve them \- JLA, accessed October 15, 2025, [https://jla.com/blog/hvac/10-common-boiler-problems-and-how-to-solve-them/](https://jla.com/blog/hvac/10-common-boiler-problems-and-how-to-solve-them/)  
28. 7 Most Common Boiler Problems and Why They Occur \- WM Buffington Company, accessed October 15, 2025, [https://wmbuffingtoncompany.com/blog/most-common-boiler-problems/](https://wmbuffingtoncompany.com/blog/most-common-boiler-problems/)  
29. Industrial Problem Diagnosis of Cooling Tower for Performance Upgradation. \- IOSR Journal, accessed October 15, 2025, [https://www.iosrjournals.org/iosr-jmce/papers/vol20-issue2/Ser-3/D2002031727.pdf](https://www.iosrjournals.org/iosr-jmce/papers/vol20-issue2/Ser-3/D2002031727.pdf)  
30. Understanding fouling in heat exchangers – Part 2 \- Heat Exchanger ..., accessed October 15, 2025, [https://heat-exchanger-world.com/understanding-fouling-in-heat-exchangers-part-2/](https://heat-exchanger-world.com/understanding-fouling-in-heat-exchangers-part-2/)  
31. What Is Fouling in a Heat Exchanger? Causes, Detection & Prevention, accessed October 15, 2025, [https://www.csidesigns.com/blog/articles/fouling-in-heat-exchangers](https://www.csidesigns.com/blog/articles/fouling-in-heat-exchangers)  
32. Common Boiler Pump Cavitation Issues: Causes, Effects, and Prevention \- Illinois Process Equipment, accessed October 15, 2025, [https://ipe-pumps.com/process-equipment/common-boiler-pump-cavitation-issues-causes-effects-and-prevention/](https://ipe-pumps.com/process-equipment/common-boiler-pump-cavitation-issues-causes-effects-and-prevention/)  
33. The Impact of Pump Cavitation on Performance and Efficiency \- AMED, accessed October 15, 2025, [https://amed-us.com/news/pump-cavitation/](https://amed-us.com/news/pump-cavitation/)  
34. What is Pump Cavitation? How cavitation of pumps can damage your system., accessed October 15, 2025, [https://blog.armstrongfluidtechnology.com/what-is-pump-cavitation-understand-how-cavitation-can-damage-your-system](https://blog.armstrongfluidtechnology.com/what-is-pump-cavitation-understand-how-cavitation-can-damage-your-system)  
35. Why Is My Boiler Short Cycling? \- HVAC.com, accessed October 15, 2025, [https://www.hvac.com/expert-advice/boiler-short-cycling/](https://www.hvac.com/expert-advice/boiler-short-cycling/)  
36. Minimize Boiler Short Cycling Losses, Energy Tips: STEAM, Steam Tip Sheet \#16 (Fact Sheet), Advanced Manufacturing Office (AMO),, accessed October 15, 2025, [https://www.energy.gov/sites/prod/files/2014/05/f16/steam16\_cycling\_losses.pdf](https://www.energy.gov/sites/prod/files/2014/05/f16/steam16_cycling_losses.pdf)  
37. What is Short-Cycling and How Can You Prevent it? \- Patterson-Kelley, accessed October 15, 2025, [https://info.pattersonkelley.com/blog/what-is-short-cycling-and-how-can-you-prevent-it](https://info.pattersonkelley.com/blog/what-is-short-cycling-and-how-can-you-prevent-it)  
38. BrickSchema/Brick: Uniform metadata schema for buildings \- GitHub, accessed October 15, 2025, [https://github.com/BrickSchema/Brick](https://github.com/BrickSchema/Brick)  
39. Introduction — Brick Ontology Documentation, accessed October 15, 2025, [https://docs.brickschema.org/](https://docs.brickschema.org/)  
40. Brick Ontology: Introduction, accessed October 15, 2025, [https://brickschema.org/](https://brickschema.org/)  
41. Brick: Towards a Unified Metadata Schema For Buildings \- Computer Science, accessed October 15, 2025, [https://cseweb.ucsd.edu/\~dehong/pdf/buildsys16-paper.pdf](https://cseweb.ucsd.edu/~dehong/pdf/buildsys16-paper.pdf)  
42. Brick \_ Metadata schema for portable smart building applications \- Synergy Labs, accessed October 15, 2025, [https://www.synergylabs.org/yuvraj/docs/balaji\_AppliedEnergy18\_BRICK.pdf](https://www.synergylabs.org/yuvraj/docs/balaji_AppliedEnergy18_BRICK.pdf)  
43. Brick Schema: Uniform Metadata in Buildings \- ProptechOS, accessed October 15, 2025, [https://proptechos.com/brick-schema/](https://proptechos.com/brick-schema/)  
44. Brick Schema | Memoori, accessed October 15, 2025, [https://www.memoori.com/wp-content/uploads/2016/06/Brick\_Schema\_Whitepaper.pdf](https://www.memoori.com/wp-content/uploads/2016/06/Brick_Schema_Whitepaper.pdf)  
45. Core Concepts — Brick Ontology Documentation, accessed October 15, 2025, [https://docs.brickschema.org/brick/concepts.html](https://docs.brickschema.org/brick/concepts.html)  
46. Modeling Data Sources \- Brick Ontology Documentation, accessed October 15, 2025, [https://docs.brickschema.org/brick/timeseries.html](https://docs.brickschema.org/brick/timeseries.html)  
47. Meters \- Brick Ontology Documentation, accessed October 15, 2025, [https://docs.brickschema.org/modeling/meters.html](https://docs.brickschema.org/modeling/meters.html)  
48. Chiller \- RealEstateCore, accessed October 15, 2025, [https://dev.realestatecore.io/ontology/Asset/Equipment/HVAC-/Chiller/Chiller](https://dev.realestatecore.io/ontology/Asset/Equipment/HVAC-/Chiller/Chiller)  
49. Relationships — Brick Ontology Documentation, accessed October 15, 2025, [https://docs.brickschema.org/brick/relationships.html](https://docs.brickschema.org/brick/relationships.html)  
50. Collections, Systems and Loops — Brick Ontology Documentation, accessed October 15, 2025, [https://docs.brickschema.org/modeling/collections.html](https://docs.brickschema.org/modeling/collections.html)  
51. Design of an Effective Ontology and Query Processor Enabling Portable Building Applications \- UC Berkeley EECS, accessed October 15, 2025, [https://www2.eecs.berkeley.edu/Pubs/TechRpts/2019/EECS-2019-106.pdf](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2019/EECS-2019-106.pdf)  
52. Metadata Schema for Buildings, accessed October 15, 2025, [https://brickschema.org/docs/Brick-Leaflet.pdf](https://brickschema.org/docs/Brick-Leaflet.pdf)  
53. Economic Impact of Fouling in Heat Exchangers \- WATCO Group, accessed October 15, 2025, [https://www.watco-group.co/fouling-impact-economical/](https://www.watco-group.co/fouling-impact-economical/)  
54. The Hidden Costs of Poor Water Quality in Industrial Cooling Systems \- tekWorx, accessed October 15, 2025, [https://www.tekworx.us/blog/the-hidden-costs-of-poor-water-quality-in-industrial-cooling-systems/](https://www.tekworx.us/blog/the-hidden-costs-of-poor-water-quality-in-industrial-cooling-systems/)  
55. The Cost of Heat Exchanger Fouling in the U. S. Industries \- OAKTrust, accessed October 15, 2025, [https://oaktrust.library.tamu.edu/handle/1969.1/92381?show=full](https://oaktrust.library.tamu.edu/handle/1969.1/92381?show=full)  
56. Understanding fouling in heat exchangers – Part one, accessed October 15, 2025, [https://heat-exchanger-world.com/understanding-fouling-in-heat-exchangers-part-one/](https://heat-exchanger-world.com/understanding-fouling-in-heat-exchangers-part-one/)