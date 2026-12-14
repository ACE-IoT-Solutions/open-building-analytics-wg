# What survives a missing mixed-air sensor

The mixed-air sensor observes the result of outdoor/return mixing before the
coils. It enables checks that distinguish an implausible mixture from a thermal
change across the coil/fan path. Removing it loses information; neither the
supply sensor nor a guessed outdoor fraction supplies an equivalent observation.

NISTIR6964 §3.2 (printed24/PDF29) explicitly identifies nine unavailable rules:
1,2,7,10,11,16,18,26 and27. The temperature-envelope checks26/27 and thermal
fraction estimates2/18 therefore drop out, as do the coil/mixed-air comparisons.
Other rules may still use supply, return and outdoor temperatures, controller
targets and commands, if their own mode/binding/current-data prerequisites hold.

A page or result must call these missing-sensor outcomes unassessed. Turning a
missing mathematical input into zero, a carried measurement, a false fault
predicate, or an inferred “healthy” label would conceal the lost coverage.

Mode determination has different inputs: occupancy and the three controller
commands, with explicit command normalization. It does not require MAT. A valid
known residual mode5 can therefore exist while MAT-dependent rules are
unassessed. Missing controller evidence is a different condition; it does not
establish residual mode5.

The declared scope is a single-duct AHU with hydronic heating/cooling and an
airside economizer. No absent-coil inference, actuator-feedback substitution,
G36 state substitution or generic temperature-point alias qualifies this topology.
