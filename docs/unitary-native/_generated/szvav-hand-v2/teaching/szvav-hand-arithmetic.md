V2 source99 erratum; frozen v1 prose retained unchanged.

# Independent native base arithmetic

Root approved protocol on2026-12-16 for drafting, with every allowed state required
in feature coverage. No conformance claim. These are hand calculations, not runtime
observations. W=0; proof=1; suppression=0; mode time=-3600; mode/alarm delay=0.
Two identical observations at0,60 contribute60 seconds then zero. False raw gives
pass, active=covered=60,fault=0; true gives fault, active=covered=fault=60.
Except FC06 minimum fraction below, primitives are exact integers/halves and sqrt25=5.

States use installed coils:1=(H100,C0,D20,E20),2=(H0,C0,D50,E20),
3=(H0,C100,D100,E20),4=(H0,C100,D20,E20),5=(H0,C0,D20,E20).
Full-command threshold is99. FC14/15 reference allowances are explicitly3,4;
included fan rise0.5 equals station metadata. SP and CSP remain distinct.

| Rule | Healthy | Fault | Boundary |
|---|---|---|---|
| FC02 | M20,R20,O10:23<min(19,9)=9 false | M0:3<9 true | M6:9<9 false |
| FC03 | M20,R20,O10:17>max(21,11)=21 false | M30:27>21 true | M24:21>21 false |
| FC05 | M20,S20:21<=(20-3)+0.5=17.5 false | S15:16<=17.5 true | S16.5:17.5<=17.5 true |
| FC06 | R20,O12,M18,total4,min1:guard8>=6;2>6 false;thermal25;minimum25;0>30 false | M12:8>0 true;thermal100;75>30 true | fraction case below |
| FC07 | S20,SP20,H100:20<19 false AND true=false | S18:18<19 true AND100>=99 true=true | S19 false; H100 admitted |
| FC08 | eS3,eM4,S20.5,M20:abs((20.5-0.5)-20)=0>sqrt(9+16)=5 false | S26.5:6>5 true | S25.5:5>5 false |
| FC09 | O20,SP20:19>(20-0.5)+1=20.5 false | O23:22>20.5 true | O21.5:20.5>20.5 false |
| FC10 | eM3,eO4,M12,O12:abs(12-12)=0>5 false | M18:6>5 true | M17:5>5 false |
| FC11 | O20,SP20:21<(20-0.5)-1=18.5 false | O16:17<18.5 true | O17.5:18.5<18.5 false |
| FC12 | S20,M20:(20-1)-0.5=18.5>=23 false | S25:23.5>=23 true | S24.5:23>=23 true |
| FC13 | S20,CSP20,C100:20>21 false AND true=false | S22:22>21 true AND100>=99 true=true | S21 false; C100 admitted |
| FC14 | CE20,CL20:0>=sqrt(9+16)-0.5=4.5 false | CE25:5>=4.5 true | CE24.5:4.5>=4.5 true |
| FC15 | HE20,HL20:0>=sqrt(9+16)+0.5=5.5 false | HL26:6>=5.5 true | HL25.5:5.5>=5.5 true |

FC06 initial draft error (preserved): an override25 was proposed for the fixed30
flow error. Root rejected it before freeze: parameter min=max=default30. No such
override is admitted. Corrected thermal boundary: R20,O12,M16,total10,min2.
Distance abs(20-16)=4>abs(12-16)=4 is false. Thermal100*((16-20)/(12-20))
=100*(-4/-8)=50 exactly. Minimum2/10 rounds to binary64
0x1.999999999999ap-3; multiplying that representable value by100 rounds to20
(0x1.4000000000000p+4). Difference50-20=30 exactly; 30>30 false.
No reassociation of100*(2/10) to200/10 is permitted.
Guard equality: R18,O12,M16.5,total4,min1; abs(18-12)=6 admitted;
distance1.5>4.5 false; thermal100*(-1.5/-6)=25 equals minimum25.
Below guard: R17,O12 gives5<6 =>unknown/input_ineligible even if OR true.
FC06 has no eO parameter; O qualification nominal allowance remains explicit.

FC04 valid60s observations0..3660,delay0,no banks. Constant state1 gives counts
null until3600,then0,0; 0>7 false. Fault alternates state1/2 at60..480 then holds
state1: at3600 eight changes in(0,3600] =>8>7 true; at3660 change60 excluded,
count7 =>7>7 false. Only[3600,3660) faults: active3660,covered60,fault60.
Boundary seven changes60..420 then state2: count7 at3600 =>false.

This table is preparatory arithmetic; it is not a complete corpus or authority freeze.
