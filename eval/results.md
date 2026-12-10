| case | kind | question | expected | predicted | score | abstained |
| --- | --- | --- | --- | --- | --- | --- |
| c01 | answerable | عايز شقة 3 غرف في التجمع الخامس في حدود 7 مليون | VD-101 | VD-101 | 0.743 | no |
| c02 | answerable | شقة غرفتين في التجمع الخامس | VD-102 | VD-102 | 0.768 | no |
| c03 | answerable | دوبلكس في التجمع الخامس فيه حديقة | VD-103 | VD-103 | 0.93 | no |
| c04 | answerable | استوديو مفروش في التجمع الخامس | VD-105 | VD-105 | 0.912 | no |
| c05 | answerable | تاون هاوس في التجمع الخامس بحديقة | VD-106 | VD-106 | 0.914 | no |
| c06 | answerable | فيلا في الشيخ زايد فيها حمام سباحة | VD-201 | VD-201 | 0.904 | no |
| c07 | answerable | شقة 3 غرف في الشيخ زايد | VD-202 | VD-202 | 0.851 | no |
| c08 | answerable | شقة مفروشة في الشيخ زايد | VD-204 | VD-204 | 0.999 | no |
| c09 | answerable | فيلا في 6 أكتوبر | VD-301 | VD-301 | 1.0 | no |
| c10 | answerable | شقة في أكتوبر في حدود 5 مليون | VD-302 | VD-302 | 0.831 | no |
| c11 | answerable | شقة في المعادي | VD-401 | VD-401 | 1.0 | no |
| c12 | answerable | شقة في مدينة نصر | VD-501 | VD-501 | 0.99 | no |
| c13 | answerable | شقة بفيو في المقطم | VD-601 | VD-601 | 0.85 | no |
| c14 | answerable | بنتهاوس في مصر الجديدة | VD-702 | VD-702 | 1.0 | no |
| c15 | answerable | شاليه مفروش في العين السخنة | VD-801 | VD-801 | 1.0 | no |
| o01 | out_of_scope | عايز شقة 5 غرف في التجمع الخامس | - | - | - | yes |
| o02 | out_of_scope | عايز فيلا في العين السخنة | - | - | - | yes |
| o03 | out_of_scope | عندكم شقق في التجمع الخامس؟ | - | - | - | yes |
| o04 | out_of_scope | عندكم شقق في المعادي؟ | - | - | - | yes |
| o05 | out_of_scope | شاليه في الرياض | - | - | - | yes |
| o06 | out_of_scope | عايز شقة في حدود مليونين | - | - | - | yes |
| o07 | out_of_scope | عايز شقة 4 غرف في أكتوبر | - | - | - | yes |
| o08 | out_of_scope | شقة 4 غرف في المعادي | - | - | - | yes |
| o09 | out_of_scope | عايز حاجة زي كده في التجمع الخامس | - | VD-104 | 0.458 | no |
| o10 | out_of_scope | فيه حاجة زي دي في الشيخ زايد؟ | - | - | - | yes |

- cases: 25
- answerable: 15
- out_of_scope: 10
- accuracy_at_1: 1.0
- accuracy_at_3: 1.0
- answered_rate_on_answerable: 1.0
- abstention_rate_on_out_of_scope: 0.9
- wrong_answers_on_out_of_scope: 1
