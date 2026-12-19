# Independent unbounded Gregorian coordinate arithmetic

No calendar/native helper is invoked. The core uses only the leap rule: divisible by4, except centuries not divisible by400. For astronomical yearY, the start ordinal is365(Y−1)+floor((Y−1)/4)−floor((Y−1)/100)+floor((Y−1)/400)+1. This floor identity also holds at/before year0. Jan1 year1970 gives365×1969+492−19+4+1=719163. Year0 starts at−365, hence epoch day−719528. Advancing400 years adds146000+100−4+1=146097 days.

The implementation brackets the year by doubling and bisects this monotone integer function; no fixed bound, datetime year range or floating approximation. It then subtracts the twelve Gregorian month lengths. The first unexecuted equivalent400-year decomposition is retained separately; this readable formulation is independently derived here, not a candidate-derived expected value. Original SQL timestamp grammar/TZ/era/TO_CHAR and monthly string labels remain separate unclosed owners.
