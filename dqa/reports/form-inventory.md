# Review form inventory

Phase 1 inspection only. No values were entered and the form was not submitted.

| Item | Detail |
| --- | --- |
| Status | success |
| Inspected at | 2026-11-22T03:38:17.299Z |
| Target | https://metric.comviva.com/dqa/ReviewForm.php |
| Final URL path | https://metric.comviva.com/dqa/ReviewForm.php |
| Page title | DQA |

## Notes

- Pre-filled text, selected options, and checked states were not collected.
- Hidden input values were not collected.
- No field was filled and the form was not submitted.

## Summary

| Kind | Count |
| --- | ---: |
| Forms | 2 |
| Text inputs | 2 |
| Textareas | 38 |
| Dropdowns | 9 |
| Radio groups | 34 |
| Checkboxes | 1 |
| Other data fields | 0 |
| Required fields detected | 0 |
| Fields needing manual mapping | 2 |
| Dependency signals | 4 |
| Hidden inputs omitted | 3 |

## Form 1

- Frame: https://metric.comviva.com/dqa/ReviewForm.php
- Form id: —
- Form name: —
- Method: —
- Action path: —
- Outside a form element: yes
- Hidden inputs omitted: 0
- Controls not visible: 1

| Order | Kind | Type | Label | Label source | Name | Id | Required | Disabled | Stable selectors |
| ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## Form 2

- Frame: https://metric.comviva.com/dqa/ReviewForm.php
- Form id: dqa
- Form name: dqa
- Method: post
- Action path: /dqa/process.php
- Outside a form element: no
- Hidden inputs omitted: 3
- Controls not visible: 0

| Order | Kind | Type | Label | Label source | Name | Id | Required | Disabled | Stable selectors |
| ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | select | select | RFR Source: | element.labels | rfr_source | rfr_source | — | no | #rfr_source [name="rfr_source"] |
| 3 | select | select | Product Unit: | element.labels | product_unit | product_unit | — | no | #product_unit [name="product_unit"] |
| 4 | select | select | Project Name: | element.labels | project_name | project_name | — | no | #project_name [name="project_name"] |
| 5 | select | select | Product: | element.labels | product_name | product_name | — | no | #product_name [name="product_name"] |
| 6 | text | text | Version: | element.labels | version | version | — | no | #version [name="version"] |
| 7 | text | text | Review Date: | row-label | review_date | review_date | — | no | #review_date [name="review_date"] |
| 9 | select | select | Customer: | element.labels | customer | customer | — | no | #customer [name="customer"] |
| 10 | select | select | Location: | element.labels | location | location | — | no | #location [name="location"] |
| 11 | select | select | Manager: | element.labels | manager | manager | — | no | #manager [name="manager"] |
| 12 | select | select | RFR #: | element.labels | srn | srn | — | no | #srn [name="srn"] |
| 13 | select | select | Delivery Against: | element.labels | Delivery_Against | Delivery_Against | — | no | #Delivery_Against [name="Delivery_Against"] |
| 14 | textarea | textarea | Defects Id(s) for the defects fixed as part of this release, respective to this project (Please provide defect id's) | element.labels | defect_id | defect_id | — | no | #defect_id [name="defect_id"] |
| 15 | textarea | textarea | Case Id(s)/SRR(s) for support issues fixed as part of this release, for this project (Please provide ZOHO case id's) | element.labels | case_id | case_id | — | no | #case_id [name="case_id"] |
| 16 | textarea | textarea | Change request Id(s) for changes getting delivered as part of this release (Please provide CR id's, Please contact your manager for the CR ID) | element.labels | cr_id | cr_id | — | no | #cr_id [name="cr_id"] |
| 17 | textarea | textarea | Purpose of the Delivery | element.labels | purpose | purpose | — | no | #purpose [name="purpose"] |
| 18 | radio | radio | Has all the code that is part of the release committed? | shared-context | q1 | — | — | no | [name="q1"] |
| 20 | textarea | textarea | Has all the code that is part of the release committed? | row-label | q1_remarks | 1_no_rem | — | no | #1_no_rem [name="q1_remarks"] |
| 21 | radio | radio | Has a complete build been performed by the engineering team after all the developers have committed in the sources? | shared-context | q2 | — | — | no | [name="q2"] |
| 23 | textarea | textarea | Has a complete build been performed by the engineering team after all the developers have committed in the sources? | row-label | q2_remarks | 2_no_rem | — | no | #2_no_rem [name="q2_remarks"] |
| 24 | radio | radio | Are all the dependencies /API signatures resolved during the build? | shared-context | q3 | — | — | no | [name="q3"] |
| 26 | textarea | textarea | Are all the dependencies /API signatures resolved during the build? | row-label | q3_remarks | 3_no_rem | — | no | #3_no_rem [name="q3_remarks"] |
| 27 | radio | radio | Are all known integration points of the customer environment/network/context handled as part of the software from the team? | shared-context | q4 | — | — | no | [name="q4"] |
| 29 | textarea | textarea | Are all known integration points of the customer environment/network/context handled as part of the software from the team? | row-label | q4_remarks | 4_no_rem | — | no | #4_no_rem [name="q4_remarks"] |
| 30 | radio | radio | Integration Testcase count Successfully executed count Failed Count All Test cases are automated? | shared-context | q5 | — | — | no | [name="q5"] |
| 32 | textarea | textarea | Integration Testcase count Successfully executed count Failed Count All Test cases are automated? | row-label | q5_remarks | 5_no_rem | — | no | #5_no_rem [name="q5_remarks"] |
| 33 | radio | radio | Are there test cases written specifically for the feature(s) added as part of the release? | shared-context | q6 | — | — | no | [name="q6"] |
| 35 | textarea | textarea | Are there test cases written specifically for the feature(s) added as part of the release? | row-label | q6_remarks | 6_no_rem | — | no | #6_no_rem [name="q6_remarks"] |
| 36 | radio | radio | Are test cases written traceable to a customer requirement? | shared-context | q7 | — | — | no | [name="q7"] |
| 38 | textarea | textarea | Are test cases written traceable to a customer requirement? | row-label | q7_remarks | 7_no_rem | — | no | #7_no_rem [name="q7_remarks"] |
| 39 | radio | radio | Are all test cases written for the features added & executed? | shared-context | q8 | — | — | no | [name="q8"] |
| 41 | textarea | textarea | Are all test cases written for the features added & executed? | row-label | q8_remarks | 8_no_rem | — | no | #8_no_rem [name="q8_remarks"] |
| 42 | radio | radio | Are all test cases passed? | shared-context | q9 | — | — | no | [name="q9"] |
| 44 | textarea | textarea | Are all test cases passed? | row-label | q9_remarks | 9_no_rem | — | no | #9_no_rem [name="q9_remarks"] |
| 45 | radio | radio | Unit Testcase count Successfully executed count Failed count All Test cases are automated? | shared-context | q10 | — | — | no | [name="q10"] |
| 47 | textarea | textarea | Unit Testcase count Successfully executed count Failed count All Test cases are automated? | row-label | q10_remarks | 10_no_rem | — | no | #10_no_rem [name="q10_remarks"] |
| 48 | radio | radio | UAP Testcase count Successully executed Count Failed count All Test cases are automated? | shared-context | q11 | — | — | no | [name="q11"] |
| 50 | textarea | textarea | UAP Testcase count Successully executed Count Failed count All Test cases are automated? | row-label | q11_remarks | 11_no_rem | — | no | #11_no_rem [name="q11_remarks"] |
| 51 | radio | radio | Are there test cases written specifically for testing end to end customer scenarios which will be used at the customer place specific to this release? | shared-context | q12 | — | — | no | [name="q12"] |
| 53 | textarea | textarea | Are there test cases written specifically for testing end to end customer scenarios which will be used at the customer place specific to this release? | row-label | q12_remarks | 12_no_rem | — | no | #12_no_rem [name="q12_remarks"] |
| 54 | radio | radio | Is there a reference document agreed with the customer for these end to end scenarios? | shared-context | q13 | — | — | no | [name="q13"] |
| 56 | textarea | textarea | Is there a reference document agreed with the customer for these end to end scenarios? | row-label | q13_remarks | 13_no_rem | — | no | #13_no_rem [name="q13_remarks"] |
| 57 | radio | radio | Are all the test cases passed? | shared-context | q14 | — | — | no | [name="q14"] |
| 59 | textarea | textarea | Are all the test cases passed? | row-label | q14_remarks | 14_no_rem | — | no | #14_no_rem [name="q14_remarks"] |
| 60 | radio | radio | Have you clearly identified all the regression test cases( Click here for the actual meaning of regression testing) applicable for this release? | shared-context | q15 | — | — | no | [name="q15"] |
| 62 | textarea | textarea | Have you clearly identified all the regression test cases( Click here for the actual meaning of regression testing) applicable for this release? | row-label | q15_remarks | 15_no_rem | — | no | #15_no_rem [name="q15_remarks"] |
| 63 | radio | radio | Are all the identified regression test cases identified executed? | shared-context | q16 | — | — | no | [name="q16"] |
| 65 | textarea | textarea | Are all the identified regression test cases identified executed? | row-label | q16_remarks | 16_no_rem | — | no | #16_no_rem [name="q16_remarks"] |
| 66 | radio | radio | Are all the identified regression test cases passed? | shared-context | q17 | — | — | no | [name="q17"] |
| 68 | textarea | textarea | Are all the identified regression test cases passed? | row-label | q17_remarks | 17_no_rem | — | no | #17_no_rem [name="q17_remarks"] |
| 69 | radio | radio | Is the readme.txt document filled completely as per the template? | shared-context | q18 | — | — | no | [name="q18"] |
| 71 | textarea | textarea | Is the readme.txt document filled completely as per the template? | row-label | q18_remarks | 18_no_rem | — | no | #18_no_rem [name="q18_remarks"] |
| 72 | radio | radio | Is the Software release notes document filled completely as per the template? | shared-context | q19 | — | — | no | [name="q19"] |
| 74 | textarea | textarea | Is the Software release notes document filled completely as per the template? | row-label | q19_remarks | 19_no_rem | — | no | #19_no_rem [name="q19_remarks"] |
| 75 | radio | radio | Are all the known issues (i.e issues which are not defects but are variations from the agreed specifications or features yet to be developed, known or found during internal testing within PU engineering teams or PVG teams or from Implementation teams or GCS teams or customers ) along with work around (if suggested by the Product team) is clearly documented in the Software Release Notes under the appropriate section? | shared-context | q20 | — | — | no | [name="q20"] |
| 77 | textarea | textarea | Are all the known issues (i.e issues which are not defects but are variations from the agreed specifications or features yet to be developed, known or found during internal testing within PU engineering teams or PVG teams or from Implementation teams or GCS teams or customers ) along with work around (if suggested by the Product team) is clearly documented in the Software Release Notes under the appropriate section? | row-label | q20_remarks | 20_no_rem | — | no | #20_no_rem [name="q20_remarks"] |
| 78 | radio | radio | Are all the open issues ( i.e issues found during internal testing within PU engineering teams or PVG teams or from Implementation teams or GCS teams or customers and for which there is no fix yet available from your team) documented in the Software Release Notes under the appropriate section? Note: If there are no open issues select YES and you are expected to State NONE under the relevant section in the Software Release note. | shared-context | q21 | — | — | no | [name="q21"] |
| 80 | textarea | textarea | Are all the open issues ( i.e issues found during internal testing within PU engineering teams or PVG teams or from Implementation teams or GCS teams or customers and for which there is no fix yet available from your team) documented in the Software Release Notes under the appropriate section? Note: If there are no open issues select YES and you are expected to State NONE under the relevant section in the Software Release note. | row-label | q21_remarks | 21_no_rem | — | no | #21_no_rem [name="q21_remarks"] |
| 81 | radio | radio | Is the rollback procedure clearly documented in the readme.txt? (Applicable only for L3 patch fixes and /or upgrades) | shared-context | q22 | — | — | no | [name="q22"] |
| 84 | textarea | textarea | Is the rollback procedure clearly documented in the readme.txt? (Applicable only for L3 patch fixes and /or upgrades) | row-label | q22_remarks | 22_no_rem | — | no | #22_no_rem [name="q22_remarks"] |
| 85 | radio | radio | Is the total activity time (Patch application time + time for Testing of the patch + time to roll back in case of failure) documented in the readme.txt? (Applicable only for L3 patch fixes and /or upgrades) | shared-context | q23 | — | — | no | [name="q23"] |
| 88 | textarea | textarea | Is the total activity time (Patch application time + time for Testing of the patch + time to roll back in case of failure) documented in the readme.txt? (Applicable only for L3 patch fixes and /or upgrades) | row-label | q23_remarks | 23_no_rem | — | no | #23_no_rem [name="q23_remarks"] |
| 89 | radio | radio | Are you confident that this release will fix the problem? (Applicable only for L3 patch fixes and /or upgrades) | shared-context | q24 | — | — | no | [name="q24"] |
| 92 | textarea | textarea | Are you confident that this release will fix the problem? (Applicable only for L3 patch fixes and /or upgrades) | row-label | q24_remarks | 24_no_rem | — | no | #24_no_rem [name="q24_remarks"] |
| 93 | radio | radio | Is the root cause analysis filled for all the L3 issues (Critical, Major & Minor) as per the template here? (Applicable only if this release contain at least one L3 fix) Download RCA Template | shared-context | q25 | — | — | no | [name="q25"] |
| 96 | textarea | textarea | Is the root cause analysis filled for all the L3 issues (Critical, Major & Minor) as per the template here? (Applicable only if this release contain at least one L3 fix) Download RCA Template | row-label | q25_remarks | 25_no_rem | — | no | #25_no_rem [name="q25_remarks"] |
| 97 | radio | radio | Is the Manager satisfied with overall quality of the Release after personally reviewing all project artifactsc/deliverables? | shared-context | q26 | — | — | no | [name="q26"] |
| 99 | textarea | textarea | Is the Manager satisfied with overall quality of the Release after personally reviewing all project artifactsc/deliverables? | row-label | q26_remarks | 26_no_rem | — | no | #26_no_rem [name="q26_remarks"] |
| 100 | radio | radio | Has Code review Done? | shared-context | q27 | — | — | no | [name="q27"] |
| 102 | textarea | textarea | Has Code review Done? | row-label | q27_remarks | 27_no_rem | — | no | #27_no_rem [name="q27_remarks"] |
| 103 | radio | radio | Has Thread ID/MSISDN Captured in the logs Has Application KPI values identified and captured in logs/cdrs | shared-context | q28 | — | — | no | [name="q28"] |
| 105 | textarea | textarea | Has Thread ID/MSISDN Captured in the logs Has Application KPI values identified and captured in logs/cdrs | row-label | q28_remarks | 28_no_rem | — | no | #28_no_rem [name="q28_remarks"] |
| 106 | radio | radio | Has design review done which covers: Alarms for Third Party Integration and Application KPIs Table structures, Partitioning Code Reusability Configuration of Features Cross Browser Compatibility for UI components Impact Analysis | shared-context | q29 | — | — | no | [name="q29"] |
| 108 | textarea | textarea | Has design review done which covers: Alarms for Third Party Integration and Application KPIs Table structures, Partitioning Code Reusability Configuration of Features Cross Browser Compatibility for UI components Impact Analysis | row-label | q29_remarks | 29_no_rem | — | no | #29_no_rem [name="q29_remarks"] |
| 109 | radio | radio | Sonar Status(No Technical Debt increase due to new code lines added or modified, For New Module : 'A' as Mandate) | shared-context | q30 | — | — | no | [name="q30"] |
| 111 | textarea | textarea | Sonar Status(No Technical Debt increase due to new code lines added or modified, For New Module : 'A' as Mandate) | row-label | q30_remarks | 30_no_rem | — | no | #30_no_rem [name="q30_remarks"] |
| 112 | radio | radio | Has load testing Done. Duration of load testing in hours | shared-context | q31 | — | — | no | [name="q31"] |
| 114 | textarea | textarea | Has load testing Done. Duration of load testing in hours | row-label | q31_remarks | 31_no_rem | — | no | #31_no_rem [name="q31_remarks"] |
| 115 | radio | radio | Is JACOCO/GCOV report available (for Major and Minor Releases.) | shared-context | q32 | — | — | no | [name="q32"] |
| 117 | textarea | textarea | Is JACOCO/GCOV report available (for Major and Minor Releases.) | row-label | q32_remarks | 32_no_rem | — | no | #32_no_rem [name="q32_remarks"] |
| 118 | radio | radio | If multiple branches are used in delivery, whether the defects fixed are taken care in all the branches and main branch and trunck | shared-context | q33 | — | — | no | [name="q33"] |
| 120 | textarea | textarea | If multiple branches are used in delivery, whether the defects fixed are taken care in all the branches and main branch and trunck | row-label | q33_remarks | 33_no_rem | — | no | #33_no_rem [name="q33_remarks"] |
| 121 | radio | radio | Have the changes are taken care in the documentation API, TM | shared-context | q34 | — | — | no | [name="q34"] |
| 123 | textarea | textarea | Have the changes are taken care in the documentation API, TM | row-label | q34_remarks | 34_no_rem | — | no | #34_no_rem [name="q34_remarks"] |
| 124 | checkbox | checkbox | I confirm that the above review was done & the findings are traceable. | element.labels | declaration | — | — | no | [name="declaration"] |

### Dropdown, radio, and checkbox options

#### select: RFR Source:

| Value | Label | Option id |
| --- | --- | --- |
| — | Select RFR Source | — |
| Compass | Compass | — |
| Jira | Jira | — |
| BMJira | BMJira | — |

#### select: Product Unit:

| Value | Label | Option id |
| --- | --- | --- |
| — | Select PU | — |
| ADG | ADG | — |
| AIO | AIO | — |
| Blue Marble | Blue Marble | — |
| CMS | CMS | — |
| CVS | CVS | — |
| DFS | DFS | — |
| MCS | MCS | — |
| SET | SET | — |
| STT | STT | — |

#### select: Project Name:

| Value | Label | Option id |
| --- | --- | --- |
| — | Select Project Name | — |

#### select: Product:

| Value | Label | Option id |
| --- | --- | --- |
| — | Select Product | — |
| ABMS | ABMS | — |
| ACP | ACP | — |
| ACSMAS | ACSMAS | — |
| AFL | AFL | — |
| AIOPs | AIOPs | — |
| API Management | API Management | — |
| APIMarketplace | APIMarketplace | — |
| ApplePay for Global Payments | ApplePay for Global Payments | — |
| Audit_Trail | Audit_Trail | — |
| AVAN | AVAN | — |
| BackupRestore | BackupRestore | — |
| BE | BE | — |
| BearerGW | BearerGW | — |
| Billing | Billing | — |
| BlueMarble Commerce | BlueMarble Commerce | — |
| BluemarbleRetail | BluemarbleRetail | — |
| BMG | BMG | — |
| BM_CRM | BM_CRM | — |
| BrandManager | BrandManager | — |
| Cachingproxy | Cachingproxy | — |
| CAFE | CAFE | — |
| Call Signature | Call Signature | — |
| Call_Completion | Call_Completion | — |
| Capture_Tool | Capture_Tool | — |
| CBS | CBS | — |
| CCA | CCA | — |
| CDUC | CDUC | — |
| CEM | CEM | — |
| ChargingGateway | ChargingGateway | — |
| ChargingProxy | ChargingProxy | — |
| Chatbot | Chatbot | — |
| CMS | CMS | — |
| Comviva Common Platform | Comviva Common Platform | — |
| Connect | Connect | — |
| ConsentGW | ConsentGW | — |
| Content Store | Content Store | — |
| COS360 | COS360 | — |
| CPaaS | CPaaS | — |
| CPP | CPP | — |
| CRBT | CRBT | — |
| CRBT_Lite | CRBT_Lite | — |
| CSM-dBill | CSM-dBill | — |
| CUIG | CUIG | — |
| Customer Care | Customer Care | — |
| DAF | DAF | — |
| Dbill | Dbill | — |
| Dbill_Lite | Dbill_Lite | — |
| DBXP | DBXP | — |
| DEM | DEM | — |
| DigitalMarketPlace | DigitalMarketPlace | — |
| DMXP | DMXP | — |
| DNC | DNC | — |
| DND | DND | — |
| DRB | DRB | — |
| DSDP | DSDP | — |
| DS_Music | DS_Music | — |
| E-CLMS | E-CLMS | — |
| E-ECAP-ETL | E-ECAP-ETL | — |
| E-J4U | E-J4U | — |
| E-Loyalty | E-Loyalty | — |
| E-RED | E-RED | — |
| E-RedCloud | E-RedCloud | — |
| E-Reporting-Jasper | E-Reporting-Jasper | — |
| E-Smart Reporting | E-Smart Reporting | — |
| E-Smart-Reporting | E-Smart-Reporting | — |
| ECP | ECP | — |
| EIR | EIR | — |
| Emagine CallCenter ENBA | Emagine CallCenter ENBA | — |
| Emagine RAM | Emagine RAM | — |
| Entertainment App | Entertainment App | — |
| EPG | EPG | — |
| Eulogy | Eulogy | — |
| ExetatApps | ExetatApps | — |
| Ezitiks | Ezitiks | — |
| Facebook S RBT | Facebook S RBT | — |
| FEA | FEA | — |
| FEHT | FEHT | — |
| FE_CMS | FE_CMS | — |
| FLARES | FLARES | — |
| Gamification | Gamification | — |
| GuiManager | GuiManager | — |
| Hawk_Eye | Hawk_Eye | — |
| HCE | HCE | — |
| Hello_Tunes | Hello_Tunes | — |
| HLR-BBT | HLR-BBT | — |
| HOLA | HOLA | — |
| HPSS Interop | HPSS Interop | — |
| HT_Facebook | HT_Facebook | — |
| HT_IVR | HT_IVR | — |
| HT_WAP | HT_WAP | — |
| HT_WEB | HT_WEB | — |
| ICR | ICR | — |
| IDEA-DRP | IDEA-DRP | — |
| ImageDB | ImageDB | — |
| Instant Config | Instant Config | — |
| Integrated Messaging | Integrated Messaging | — |
| iPACS BPRM | iPACS BPRM | — |
| IRIS | IRIS | — |
| ISCE | ISCE | — |
| IVR | IVR | — |
| Kidzone-App | Kidzone-App | — |
| Kisom | Kisom | — |
| Kokila | Kokila | — |
| Ldapter | Ldapter | — |
| LEAP | LEAP | — |
| License Management | License Management | — |
| Licensing | Licensing | — |
| Logserver | Logserver | — |
| Log_Tracer | Log_Tracer | — |
| LWSG_CCPU | LWSG_CCPU | — |
| LWSG_Nexgen | LWSG_Nexgen | — |
| m-Money | m-Money | — |
| MAC | MAC | — |
| MAF_CCPU | MAF_CCPU | — |
| MAF_Nexgen | MAF_Nexgen | — |
| mBAS | mBAS | — |
| MCA | MCA | — |
| MCM | MCM | — |
| MDP | MDP | — |
| MDP CEM | MDP CEM | — |
| MenuManagement | MenuManagement | — |
| Messaging Firewall | Messaging Firewall | — |
| MFS-EIG | MFS-EIG | — |
| MFS-HSM_Adaptor | MFS-HSM_Adaptor | — |
| MIG | MIG | — |
| MIG_RTSP | MIG_RTSP | — |
| mKaraoke | mKaraoke | — |
| MMSC | MMSC | — |
| MMTP | MMTP | — |
| MNP_Proxy | MNP_Proxy | — |
| Mobile App Suite | Mobile App Suite | — |
| MobileApp | MobileApp | — |
| MobileGame | MobileGame | — |
| Mobilytix 3.x | Mobilytix 3.x | — |
| Mobilytix 7.x | Mobilytix 7.x | — |
| Mobilytix AIx | Mobilytix AIx | — |
| MobiLytix iEOCN | MobiLytix iEOCN | — |
| MobiLytix Rewards | MobiLytix Rewards | — |
| MobiLytix Rewards Retail | MobiLytix Rewards Retail | — |
| MobiLytix UCG | MobiLytix UCG | — |
| MobiLytixIRIS | MobiLytixIRIS | — |
| Mobiquity | Mobiquity | — |
| MobiquityOne_Wallet | MobiquityOne_Wallet | — |
| Mobiquity_One | Mobiquity_One | — |
| MoMo | MoMo | — |
| Mooditt-Celeb | Mooditt-Celeb | — |
| mpos_reliance_jio | mpos_reliance_jio | — |
| MRTM | MRTM | — |
| MSDP | MSDP | — |
| MSP | MSP | — |
| mWallet HCE | mWallet HCE | — |
| MyWorld | MyWorld | — |
| My_Tunes | My_Tunes | — |
| NanoNoc | NanoNoc | — |
| NBA | NBA | — |
| NetGuy | NetGuy | — |
| Ngage | Ngage | — |
| NMS | NMS | — |
| Notification Management System | Notification Management System | — |
| NSCM | NSCM | — |
| NSM | NSM | — |
| OAM | OAM | — |
| Omega | Omega | — |
| OperatorBilling | OperatorBilling | — |
| P2A Apps | P2A Apps | — |
| PACS | PACS | — |
| PartnerManagement | PartnerManagement | — |
| payPLUS | payPLUS | — |
| PCEF | PCEF | — |
| PCM | PCM | — |
| PCRF | PCRF | — |
| PEC | PEC | — |
| PMS | PMS | — |
| PreTUPS | PreTUPS | — |
| RACE | RACE | — |
| RB | RB | — |
| RechargeMe | RechargeMe | — |
| Recommendation Engine | Recommendation Engine | — |
| Request Mediator | Request Mediator | — |
| RevenuePlus | RevenuePlus | — |
| RichSMS | RichSMS | — |
| RIO | RIO | — |
| RR8 SIT | RR8 SIT | — |
| RRBT | RRBT | — |
| Sandbox | Sandbox | — |
| SCC | SCC | — |
| SDP Notify | SDP Notify | — |
| SDPI | SDPI | — |
| SE | SE | — |
| SelfCare | SelfCare | — |
| Service Definition | Service Definition | — |
| Services & Profile Management | Services & Profile Management | — |
| Signalling | Signalling | — |
| SIM and Phonebook Backup | SIM and Phonebook Backup | — |
| SIP_ADAPTER | SIP_ADAPTER | — |
| Smart VAS | Smart VAS | — |
| SmartApp | SmartApp | — |
| SmartOBD | SmartOBD | — |
| SMC | SMC | — |
| SMS Apps | SMS Apps | — |
| SMSGW | SMSGW | — |
| SMSP | SMSP | — |
| SMSR | SMSR | — |
| SMSR_CID | SMSR_CID | — |
| SMS_HUB | SMS_HUB | — |
| SnD | SnD | — |
| Social VAS | Social VAS | — |
| SongSearch | SongSearch | — |
| SRAssistant | SRAssistant | — |
| STACK | STACK | — |
| STKMediation | STKMediation | — |
| Storefront | Storefront | — |
| Subscription Engine | Subscription Engine | — |
| Televoting IVR | Televoting IVR | — |
| TLP | TLP | — |
| TokenVault | TokenVault | — |
| TraceStars-Celenova | TraceStars-Celenova | — |
| TSLEE | TSLEE | — |
| UDXP | UDXP | — |
| UNO | UNO | — |
| USP Apps | USP Apps | — |
| USSD Apps | USSD Apps | — |
| USSD Apps(MLS) | USSD Apps(MLS) | — |
| USSD Apps[WEBAXN] | USSD Apps[WEBAXN] | — |
| USSD Gateway | USSD Gateway | — |
| USSD MGMT | USSD MGMT | — |
| USSD Rep | USSD Rep | — |
| USSD WiFi | USSD WiFi | — |
| VAS Aggregator | VAS Aggregator | — |
| VMS | VMS | — |
| Voice Portal | Voice Portal | — |
| VOP | VOP | — |
| Wallet | Wallet | — |
| WAP | WAP | — |
| WAPGW | WAPGW | — |
| WebAxn | WebAxn | — |
| WebTop | WebTop | — |
| WEB_WAP | WEB_WAP | — |

#### select: Customer:

| Value | Label | Option id |
| --- | --- | --- |
| — | — | — |
| 9Mobile | 9Mobile | — |
| ABC | ABC | — |
| ABSA Bank | ABSA Bank | — |
| Adya Technology Co | Adya Technology Co | — |
| AfghanTelecom | AfghanTelecom | — |
| Africell | Africell | — |
| AFS-Neo | AFS-Neo | — |
| AGB | AGB | — |
| Ahli Bank | Ahli Bank | — |
| Aircel | Aircel | — |
| Airtel | Airtel | — |
| Airtel Content | Airtel Content | — |
| Airtel Tigo | Airtel Tigo | — |
| AIS | AIS | — |
| ALTICE-Orange | ALTICE-Orange | — |
| Amdocs | Amdocs | — |
| ANZ | ANZ | — |
| ApplogiQ | ApplogiQ | — |
| Arab Bank | Arab Bank | — |
| Arab Financial Services | Arab Financial Services | — |
| Areeba | Areeba | — |
| Asia Commercial Bank | Asia Commercial Bank | — |
| ASIACELL | ASIACELL | — |
| AT&T | AT&T | — |
| Atlantique Telecom | Atlantique Telecom | — |
| ATOM | ATOM | — |
| ATOMA | ATOMA | — |
| ATS | ATS | — |
| Awalnet | Awalnet | — |
| Azampay | Azampay | — |
| Banglalink | Banglalink | — |
| BankMuscat | BankMuscat | — |
| Barclays | Barclays | — |
| Batelco | Batelco | — |
| BMCI | BMCI | — |
| BoostMobile | BoostMobile | — |
| BPM | BPM | — |
| BTC | BTC | — |
| C3NTRO | C3NTRO | — |
| Cassava Fintech | Cassava Fintech | — |
| CelCom | CelCom | — |
| Cell C | Cell C | — |
| CityCell | CityCell | — |
| Claro | Claro | — |
| Claro CA | Claro CA | — |
| Claro Centro America | Claro Centro America | — |
| Comverse | Comverse | — |
| Constl | Constl | — |
| CPW | CPW | — |
| Cricket_Wireless | Cricket_Wireless | — |
| CRIS | CRIS | — |
| CSKY | CSKY | — |
| Dahabshiil | Dahabshiil | — |
| DBBL | DBBL | — |
| Dhiraagu | Dhiraagu | — |
| Dialog | Dialog | — |
| Digitel | Digitel | — |
| DTAC | DTAC | — |
| DU | DU | — |
| EcoKash | EcoKash | — |
| Econet | Econet | — |
| ECP | ECP | — |
| Elcom | Elcom | — |
| ENDA | ENDA | — |
| Epic | Epic | — |
| Equity | Equity | — |
| Ericsson | Ericsson | — |
| ET | ET | — |
| Ethio Telecom | Ethio Telecom | — |
| Etisalat | Etisalat | — |
| ETL | ETL | — |
| FCB | FCB | — |
| FDC | FDC | — |
| Finserve Africa Limited | Finserve Africa Limited | — |
| FnP | FnP | — |
| Free | Free | — |
| FT Orange | FT Orange | — |
| FT_Orange | FT_Orange | — |
| Gabon Telecom | Gabon Telecom | — |
| Geocell | Geocell | — |
| GETESA | GETESA | — |
| GetLisa | GetLisa | — |
| Globacom | Globacom | — |
| Global Money Exchange | Global Money Exchange | — |
| Global Payments | Global Payments | — |
| Glovinus | Glovinus | — |
| GNOC | GNOC | — |
| Gourmet | Gourmet | — |
| GPay | GPay | — |
| Grameen Phone | Grameen Phone | — |
| Grand Tech | Grand Tech | — |
| GRSIA | GRSIA | — |
| GT and T | GT and T | — |
| Hedonmark | Hedonmark | — |
| HitsUnitel | HitsUnitel | — |
| Hutch | Hutch | — |
| Hutchison | Hutchison | — |
| Hutchison Telecom | Hutchison Telecom | — |
| IBM | IBM | — |
| IBM Datacom | IBM Datacom | — |
| IBM Global Business Services (Airtel) | IBM Global Business Services (Airtel) | — |
| IBM India | IBM India | — |
| IBM Maxis | IBM Maxis | — |
| IBS | IBS | — |
| ICDX | ICDX | — |
| ICICI Bank | ICICI Bank | — |
| Idea | Idea | — |
| IDFC | IDFC | — |
| Indosat | Indosat | — |
| Indosat Ooredoo | Indosat Ooredoo | — |
| Internal | Internal | — |
| Internal Testing | Internal Testing | — |
| International Bank | International Bank | — |
| INWI | INWI | — |
| IOH | IOH | — |
| IUSACell | IUSACell | — |
| Jambo_Telecom | Jambo_Telecom | — |
| Jawwal | Jawwal | — |
| KICB | KICB | — |
| Koban | Koban | — |
| Korek Telecom | Korek Telecom | — |
| Kotak | Kotak | — |
| KPN | KPN | — |
| KSA | KSA | — |
| Lebara | Lebara | — |
| Lyca | Lyca | — |
| Lyca Mobile | Lyca Mobile | — |
| M-CELL | M-CELL | — |
| Maroc Telecom | Maroc Telecom | — |
| Mascom | Mascom | — |
| Masmovil | Masmovil | — |
| Mauritel | Mauritel | — |
| MBS | MBS | — |
| MCI | MCI | — |
| Meditel | Meditel | — |
| Meethaq Bank | Meethaq Bank | — |
| Metronet | Metronet | — |
| MFS | MFS | — |
| Mirzin | Mirzin | — |
| MLS | MLS | — |
| Mobifone | Mobifone | — |
| Mobilecom | Mobilecom | — |
| Mobily | Mobily | — |
| Mobinil | Mobinil | — |
| Moldcell | Moldcell | — |
| Mooditt | Mooditt | — |
| Movilred | Movilred | — |
| Movitel | Movitel | — |
| MPT | MPT | — |
| MTN | MTN | — |
| MTNL | MTNL | — |
| MTS | MTS | — |
| Muni Telecom | Muni Telecom | — |
| Myanmar Post and Telecommunications | Myanmar Post and Telecommunications | — |
| Mytel | Mytel | — |
| Natcom | Natcom | — |
| Nationlink | Nationlink | — |
| NBK | NBK | — |
| Ncell | Ncell | — |
| NDPC | NDPC | — |
| NEOM | NEOM | — |
| Nepal Telecom | Nepal Telecom | — |
| Nokia | Nokia | — |
| NPDC | NPDC | — |
| Nuevatel | Nuevatel | — |
| OAB | OAB | — |
| OI | OI | — |
| Oman | Oman | — |
| Omantel | Omantel | — |
| Oman_Mobile | Oman_Mobile | — |
| Onatel | Onatel | — |
| Ooredoo | Ooredoo | — |
| Optus | Optus | — |
| Orange | Orange | — |
| Orange Sonatel | Orange Sonatel | — |
| OSN | OSN | — |
| Pagos Digitales Peruanos | Pagos Digitales Peruanos | — |
| Petra Jordanian Mobile Telecommunications | Petra Jordanian Mobile Telecommunications | — |
| Proximus | Proximus | — |
| PSVB | PSVB | — |
| PVG Certification | PVG Certification | — |
| Qcell | Qcell | — |
| QNB | QNB | — |
| Qubee | Qubee | — |
| Qvantel | Qvantel | — |
| Raceed | Raceed | — |
| RealNetwork | RealNetwork | — |
| RelianceJIO | RelianceJIO | — |
| Remis | Remis | — |
| RighTel | RighTel | — |
| RKE | RKE | — |
| RoadMap | RoadMap | — |
| Robi | Robi | — |
| Roshan Telecom | Roshan Telecom | — |
| RouteSMS | RouteSMS | — |
| Safaricom | Safaricom | — |
| SBI Card | SBI Card | — |
| Smartfren | Smartfren | — |
| Smithonics | Smithonics | — |
| Somtel | Somtel | — |
| Sonatel Mobiles | Sonatel Mobiles | — |
| Sonda | Sonda | — |
| Sotelma | Sotelma | — |
| Spain | Spain | — |
| Starhub | Starhub | — |
| STC | STC | — |
| Sunberry | Sunberry | — |
| Syriatel | Syriatel | — |
| SYS4IT GmbH | SYS4IT GmbH | — |
| Systech Project FZC | Systech Project FZC | — |
| T2Mobile | T2Mobile | — |
| Taqniat | Taqniat | — |
| TARGET | TARGET | — |
| Tataplay | Tataplay | — |
| TataSky | TataSky | — |
| TechM | TechM | — |
| Tech_Mah HCPT | Tech_Mah HCPT | — |
| Telecel | Telecel | — |
| Telefonica | Telefonica | — |
| Telenity | Telenity | — |
| TelKom | TelKom | — |
| TICT | TICT | — |
| Tigo | Tigo | — |
| TIM | TIM | — |
| TMcell | TMcell | — |
| TNM | TNM | — |
| Togocell | Togocell | — |
| Totsco | Totsco | — |
| TPG Australia | TPG Australia | — |
| Trace TV | Trace TV | — |
| Triyakom | Triyakom | — |
| TTSL | TTSL | — |
| U9 | U9 | — |
| UCell | UCell | — |
| Uganda_Telecom | Uganda_Telecom | — |
| Umniah | Umniah | — |
| Uninor | Uninor | — |
| Unitel | Unitel | — |
| UPS | UPS | — |
| Videocon | Videocon | — |
| VietnamMobile | VietnamMobile | — |
| Viettel | Viettel | — |
| Vinaphone | Vinaphone | — |
| Virgin | Virgin | — |
| Viva | Viva | — |
| VIVO | VIVO | — |
| VNPT | VNPT | — |
| Vodacom | Vodacom | — |
| Vodafone | Vodafone | — |
| Vodafone Ziggo | Vodafone Ziggo | — |
| Vodafone-Idea Ltd | Vodafone-Idea Ltd | — |
| Volvo Car Corporation | Volvo Car Corporation | — |
| WEBAXN | WEBAXN | — |
| Wipro Infotech | Wipro Infotech | — |
| WOM | WOM | — |
| XL Axiata | XL Axiata | — |
| Y-Telecom | Y-Telecom | — |
| Yalla Pay | Yalla Pay | — |
| Yemen Mobile | Yemen Mobile | — |
| Zain | Zain | — |

#### select: Location:

| Value | Label | Option id |
| --- | --- | --- |
| — | Please Select | — |

#### select: Manager:

| Value | Label | Option id |
| --- | --- | --- |
| — | Select Manager | — |
| abdul.mateen | Abdul Mateen(abdul.mateen) | — |
| abdul.pasha | Abdul Sadiq Pasha(abdul.pasha) | — |
| abhai.srivastava | Abhai Srivastava(abhai.srivastava) | — |
| abhijeet.agrawal1 | Abhijeet Agrawal(abhijeet.agrawal1) | — |
| abhijeet.ghude | Abhijeet Ajay Ghude(abhijeet.ghude) | — |
| abhijeet.kolte | Abhijeet Vaman Kolte(abhijeet.kolte) | — |
| abhijit.priyadarshi | Abhijit Priyadarshi(abhijit.priyadarshi) | — |
| abhilasha.dwivedi | Abhilasha Dwivedi(abhilasha.dwivedi) | — |
| abhishek.gupta | Abhishek Gupta(abhishek.gupta) | — |
| abhishek.kumar5 | Abhishek Kumar(abhishek.kumar5) | — |
| abhishek.kumar8 | Abhishek Kumar(abhishek.kumar8) | — |
| abhishek.singh5 | Abhishek Kumar Singh(abhishek.singh5) | — |
| abhishek.mathias | Abhishek Mathias(abhishek.mathias) | — |
| abhishek.pandey | Abhishek Pandey(abhishek.pandey) | — |
| abhishek.tikkiwal | Abhishek Tikkiwal(abhishek.tikkiwal) | — |
| abhishek.verma1 | Abhishek Verma(abhishek.verma1) | — |
| abinash.mallik | Abinash Mallik(abinash.mallik) | — |
| abubackkar.s | Abubackkar Shithik(abubackkar.s) | — |
| aditya.dhruva | Aditya Dhruva(aditya.dhruva) | — |
| ajay.jha | Ajay Jha(ajay.jha) | — |
| ajeet.shekhawat | Ajeet Singh Shekhawat(ajeet.shekhawat) | — |
| akash.pandey | Akash Pandey(akash.pandey) | — |
| akhilesh.mittal1 | Akhilesh Mittal(akhilesh.mittal1) | — |
| akshat.jain | Akshat Jain(akshat.jain) | — |
| akshat.jhingran | Akshat Jhingran(akshat.jhingran) | — |
| akshay.tyagi | Akshay Tyagi(akshay.tyagi) | — |
| alaru.sharan | Alaru Narasimha Sai Sharan(alaru.sharan) | — |
| asardella | Alejandro Sardella(asardella) | — |
| alidad | Alidad .(alidad) | — |
| alluru.navesh | Alluru Navesh(alluru.navesh) | — |
| alon.naftaly | Alon Naftaly(alon.naftaly) | — |
| amadou.sy | Amadou Sy(amadou.sy) | — |
| aman.sahni | Aman Sahni(aman.sahni) | — |
| ameya.wagh | Ameya Arvind Wagh(ameya.wagh) | — |
| amini.mnzava | Amini Mnzava(amini.mnzava) | — |
| amit.sajwan | Amit Sajwan(amit.sajwan) | — |
| amit.verma | Amit Verma(amit.verma) | — |
| amitav.kanungo | Amitav Kanungo(amitav.kanungo) | — |
| amrit.borah | Amrit Borah(amrit.borah) | — |
| anand.kumar1 | Anand Kumar(anand.kumar1) | — |
| anand.tripathy | Anand Kumar Tripathi(anand.tripathy) | — |
| anand.sagar | Anand Sagar(anand.sagar) | — |
| aniket.kumar | Aniket Kumar(aniket.kumar) | — |
| anil.nimesh | Anil Gautam(anil.nimesh) | — |
| anil_kumar | Anil Kumar(anil_kumar) | — |
| anil.kumar3 | Anil Kumar(anil.kumar3) | — |
| anil.thalor | Anil Thalor(anil.thalor) | — |
| anil.yadav6 | Anil Yadav(anil.yadav6) | — |
| anirban.p | Anirban Pramanick(anirban.p) | — |
| anish.mathews | Anish Mathews Palakunnathu(anish.mathews) | — |
| anita.sharma1 | Anita .(anita.sharma1) | — |
| anitha.munagala | Anitha Munagala(anitha.munagala) | — |
| anju.kalra | Anju Kalra(anju.kalra) | — |
| anju.warrier | Anju S Warrier(anju.warrier) | — |
| ankit.gaur | Ankit Gaur(ankit.gaur) | — |
| ankit.gupta5 | Ankit Gupta(ankit.gupta5) | — |
| ankit.kumar7 | Ankit Kumar(ankit.kumar7) | — |
| ankit.lal | Ankit Lal(ankit.lal) | — |
| ankur.bagla | Ankur Bagla(ankur.bagla) | — |
| ankur.girdhar1 | Ankur Girdhar(ankur.girdhar1) | — |
| ankur.kushwaha | Ankur kumar Kushwaha(ankur.kushwaha) | — |
| ankur.sharma3 | Ankur Sharma(ankur.sharma3) | — |
| ankush.choudhary1 | Ankush Choudhary(ankush.choudhary1) | — |
| annapurna | Annapurna Ramachandra(annapurna) | — |
| anoop.singh | Anoop Kumar Singh(anoop.singh) | — |
| anshika.aggarwal | Anshika Aggarwal(anshika.aggarwal) | — |
| Anshul.Jain1 | Anshul Kumar Jain(Anshul.Jain1) | — |
| antony.suresh | Antony M Suresh(antony.suresh) | — |
| anuj.bansal | Anuj Bansal(anuj.bansal) | — |
| anuj.goel | Anuj Goel(anuj.goel) | — |
| anuj.chauhan | Anuj Kumar Chauhan(anuj.chauhan) | — |
| anuj.chauhan1 | Anuj Kumar Chauhan(anuj.chauhan1) | — |
| anuj.dhiman1 | Anuj Kumar Dhiman(anuj.dhiman1) | — |
| anup.kumar2 | Anup Kumar(anup.kumar2) | — |
| anusha.misra | Anusha Misra(anusha.misra) | — |
| arabinda.dash | Arabinda Dash(arabinda.dash) | — |
| aravinda.n | Aravinda N(aravinda.n) | — |
| aritra.upadhyay | Aritra Upadhyay(aritra.upadhyay) | — |
| arjun.marwaha | Arjun Marwaha(arjun.marwaha) | — |
| arjun.rawal | Arjun Singh Rawal(arjun.rawal) | — |
| arjun.verma1 | Arjun Verma(arjun.verma1) | — |
| arpan.mondal | Arpan Mondal(arpan.mondal) | — |
| arpit.shah | Arpit Shah(arpit.shah) | — |
| arun.pandey1 | Arun Kumar Pandey(arun.pandey1) | — |
| Arundathi.S | Arundathi S(Arundathi.S) | — |
| arvind.chauhan1 | Arvind Chauhan(arvind.chauhan1) | — |
| asdullah.khan1 | Asdullah Khan(asdullah.khan1) | — |
| aseem.kumar | Aseem Kumar(aseem.kumar) | — |
| ashish.batheja | Ashish Batheja(ashish.batheja) | — |
| ashish.bose | Ashish Bose(ashish.bose) | — |
| ashish.gupta | Ashish Gupta(ashish.gupta) | — |
| ashish.sirsikar | Ashish Laxmanrao Sirsikar(ashish.sirsikar) | — |
| ashish.sharma3 | Ashish Sharma(ashish.sharma3) | — |
| ashish.srivastava1 | Ashish Srivastava(ashish.srivastava1) | — |
| ashitha.p | Ashitha P(ashitha.p) | — |
| ashutosh.kumar | Ashutosh Kumar Choudhary(ashutosh.kumar) | — |
| ashutosh.singh3 | Ashutosh Kumar Singh(ashutosh.singh3) | — |
| ashutosh.mishra1 | Ashutosh Mishra(ashutosh.mishra1) | — |
| avneesh.chaurasia | Avneesh Kumar Chaurasia(avneesh.chaurasia) | — |
| ayush.mawandia | Ayush Mawandia(ayush.mawandia) | — |
| ayyappa.bhusamsetti1 | Ayyappa Bhusamsetti(ayyappa.bhusamsetti1) | — |
| azad.chauhan | Azad Singh Chauhan(azad.chauhan) | — |
| bachir.tonga | Bachir Tonga(bachir.tonga) | — |
| balamurugan.v | Balamurugan Venkatachalam(balamurugan.v) | — |
| raviprasad.p | Bangalore Padmanabhan Raviprasad(raviprasad.p) | — |
| barjinder.singh1 | Barjinder Singh(barjinder.singh1) | — |
| bhagyashree.p | Bhagyashree Pattanayak(bhagyashree.p) | — |
| bharath.vp | Bharath VP(bharath.vp) | — |
| bhoopathi.k | Bhoopathi Kummara(bhoopathi.k) | — |
| bhrigumoni.rabha | Bhrigumoni Das Rabha(bhrigumoni.rabha) | — |
| bhupesh.mouar | Bhupesh Kumar Mouar(bhupesh.mouar) | — |
| bhushan.nagendra | Bhushan Nagendra(bhushan.nagendra) | — |
| biju.kp | Biju K.P.(biju.kp) | — |
| binish.t | Binish T(binish.t) | — |
| binoy.shaw | Binoy Raj Shaw(binoy.shaw) | — |
| brandon.briggs | Brandon Scott Briggs(brandon.briggs) | — |
| brijesh.gupta | Brijesh Gupta(brijesh.gupta) | — |
| brijpal.singh | Brijpal Singh(brijpal.singh) | — |
| Chaitanya.naik | Chaitanya Naik(Chaitanya.naik) | — |
| chandan.tripathy1 | Chandan Chandrasekhar Tripathy(chandan.tripathy1) | — |
| chandrashekhar.bhute | Chandrashekhar Bhute(chandrashekhar.bhute) | — |
| chidambaranathan.k | Chidambaranathan Krishnan(chidambaranathan.k) | — |
| chirantan.sharma | Chirantan Sharma(chirantan.sharma) | — |
| corey.ganzman | Corey Ganzman(corey.ganzman) | — |
| csanchez1 | Cristian Daniel Sanchez(csanchez1) | — |
| darshan.sanghvi | Darshan K Sanghvi(darshan.sanghvi) | — |
| dattaswarup.satoskar | Dattaswarup.V. Kamat Satoskar(dattaswarup.satoskar) | — |
| daulat.bhama | Daulat Singh Bhama(daulat.bhama) | — |
| davender.rana | Davender Rana(davender.rana) | — |
| daya.shanker1 | Daya Shanker(daya.shanker1) | — |
| deed.singh | Deed Singh(deed.singh) | — |
| deepak.garg | Deepak Garg(deepak.garg) | — |
| deepak.kharb | Deepak Kharb(deepak.kharb) | — |
| deepak.sahu | Deepak Sahu(deepak.sahu) | — |
| deepak.sharma5 | Deepak Sharma(deepak.sharma5) | — |
| deepak.singh1 | Deepak Singh(deepak.singh1) | — |
| deepak.singhal2 | Deepak Singhal(deepak.singhal2) | — |
| deepank.k | Deepank Khandelwal(deepank.k) | — |
| dsuarez | Deivid Alexander Suarez Nino(dsuarez) | — |
| desh.kumar1 | Desh Kumar(desh.kumar1) | — |
| deshbandhu.bansal | Deshbandhu Bansal(deshbandhu.bansal) | — |
| sarekokku.prasad | Devaprasad Sarekokku(sarekokku.prasad) | — |
| devender.dangwal | Devender Dangwal(devender.dangwal) | — |
| dharmendra.m | Dharmendra Maurya(dharmendra.m) | — |
| dhaval.patil | Dhaval Girdhar Patil(dhaval.patil) | — |
| dheeraj.chhabra1 | Dheeraj Chhabra(dheeraj.chhabra1) | — |
| dheerendra.tomar | Dheerendra Singh Tomar(dheerendra.tomar) | — |
| dinesh.codhadu | Dinesh Chandra Codhadu(dinesh.codhadu) | — |
| dinesh.pathak | Dinesh Chandra Pathak(dinesh.pathak) | — |
| dipten.halder | Dipten Halder(dipten.halder) | — |
| disha.malhotra | Disha Khanna(disha.malhotra) | — |
| divakar.solanki1 | Divakar Solanki(divakar.solanki1) | — |
| divyank.kumar | Divyank Kumar(divyank.kumar) | — |
| diwakar | Diwakar .(diwakar) | — |
| domenico.blefari | Domenico Blefari(domenico.blefari) | — |
| dominik.finke | Dominik Finke(dominik.finke) | — |
| lenin.babu | Edula Lenin Babu(lenin.babu) | — |
| earredondo | Eider Leandro Cardona Arredondo(earredondo) | — |
| ekta.pratap | Ekta Pratap(ekta.pratap) | — |
| elie.haddad | Elie El Haddad(elie.haddad) | — |
| elson.dsa | Elson Dsa(elson.dsa) | — |
| ftomchinsky | Fanny Tomchinsky(ftomchinsky) | — |
| frederique.wasseu | Frederique Maraise Wasseu(frederique.wasseu) | — |
| gadi.narasimhappa | Gadi Narasimhappa(gadi.narasimhappa) | — |
| ganeshmurthy.p | Ganeshmurthy Patil(ganeshmurthy.p) | — |
| gaurav.agarwal | Gaurav Agarwal(gaurav.agarwal) | — |
| gaurav.gupta5 | Gaurav Gupta(gaurav.gupta5) | — |
| gaurav.manchanda | Gaurav Manchanda(gaurav.manchanda) | — |
| gaurav.sharma3 | Gaurav Sharma(gaurav.sharma3) | — |
| gaurav.srivastava | Gaurav Srivastava(gaurav.srivastava) | — |
| gaurav.verma | Gaurav Verma(gaurav.verma) | — |
| gautam.sinha | Gautam Sinha(gautam.sinha) | — |
| geetha.m | Geetha M(geetha.m) | — |
| george.thekkekara | George Thomas Thekkekara(george.thekkekara) | — |
| dirk.vandenbroek | Gerardus Wilhelmus Franciscus Van den Broek(dirk.vandenbroek) | — |
| gopal | Gopal .(gopal) | — |
| gopal.tyagi | Gopal Krishna Tyagi(gopal.tyagi) | — |
| gouri.shankar | Gouri Shankar(gouri.shankar) | — |
| gourish.mahale1 | Gourish Pradeep Mahale(gourish.mahale1) | — |
| gowthaman.tamilarasu | Gowthaman Tamilarasu(gowthaman.tamilarasu) | — |
| greg.armstrong | Greg Armstrong(greg.armstrong) | — |
| g.krishnamurthy | Gundmi Krishnamurthy(g.krishnamurthy) | — |
| guruprasad.b | Guruprasad Balasubramanyam(guruprasad.b) | — |
| Hani.Arafat | Hani Arafat(Hani.Arafat) | — |
| hanu.bhambi | Hanu Bhambi(hanu.bhambi) | — |
| hanuman.kulria | Hanuman Kulria(hanuman.kulria) | — |
| hanumanthreddy.t | Hanumanthreddy Tetali(hanumanthreddy.t) | — |
| harish.gouda | Harish Gouda(harish.gouda) | — |
| harshdeep.arora | Harshdeep Singh Arora(harshdeep.arora) | — |
| hemant.gaur | Hemant Gaur(hemant.gaur) | — |
| hemraj.solanki | Hemraj Jibhau Solanki(hemraj.solanki) | — |
| himanshu.bajpai | Himanshu Bajpai(himanshu.bajpai) | — |
| himanshu.garg | Himanshu Garg(himanshu.garg) | — |
| himanshu.mathur1 | Himanshu Mathur(himanshu.mathur1) | — |
| hrushikesh.patil | Hrushikesh Chandrakant Patil(hrushikesh.patil) | — |
| jalaj.kumar | Jalaj Kumar(jalaj.kumar) | — |
| javed.ansari | Javed Ansari(javed.ansari) | — |
| jayant.dasgupta | Jayant Dasgupta(jayant.dasgupta) | — |
| jayanth.m | Jayanth M(jayanth.m) | — |
| suresh.jayanty | Jayanty Lalitha Venkata Rama Suresh(suresh.jayanty) | — |
| Jeet.s | Jeet Singh(Jeet.s) | — |
| jens.voigt | Jens Voigt(jens.voigt) | — |
| jitendra.singh1 | Jitendra Singh(jitendra.singh1) | — |
| jitendra.rathod | Jitendra Singh Rathod(jitendra.rathod) | — |
| j.singh | Jiwateshwar Singh(j.singh) | — |
| joab.ondiro | Joab Fredrick Ondiro(joab.ondiro) | — |
| joao.martins | Joao Martins(joao.martins) | — |
| johny.lalchandani | Johny R Lalchandani(johny.lalchandani) | — |
| Joohi.ansari | Joohi Safana Aashmi Mohamed Ansari(Joohi.ansari) | — |
| joseph.parada | Joseph Fernando Lopez Parada(joseph.parada) | — |
| jpironio | Julio Cesar Pironio(jpironio) | — |
| kalyan.s | Kalyanasundaram Sivasubramaniam(kalyan.s) | — |
| kamalabha.b | Kamalabha Bhattacharjee(kamalabha.b) | — |
| kamalesh.chettiyar | Kamalesh Srinivasan Chettiyar(kamalesh.chettiyar) | — |
| kamesh.prasad | Kamesh Prasad(kamesh.prasad) | — |
| kanika.parnami | Kanika Parnami(kanika.parnami) | — |
| kapil.hagone | Kapil Champatrao Hagone(kapil.hagone) | — |
| kavitha.e1 | Kavitha E(kavitha.e1) | — |
| kelly.rijksen | Kelly Rijksen(kelly.rijksen) | — |
| krishna.chaitanya | Krishna Chaitanya M(krishna.chaitanya) | — |
| kshitiz.gaur | Kshitiz Gaur(kshitiz.gaur) | — |
| rohit.singh3 | Kumar Rohit Singh(rohit.singh3) | — |
| kunal.breja | Kunal Breja(kunal.breja) | — |
| kunal.wadhwa | Kunal Wadhwa(kunal.wadhwa) | — |
| kush.patel | Kush Patel(kush.patel) | — |
| lakshya.gupta | Lakshya Gupta(lakshya.gupta) | — |
| lcentis | Luis Maria Centis(lcentis) | — |
| madhur.sharma | Madhur Sharma(madhur.sharma) | — |
| maharudrappa | Maharudrappa Annarao Biradar(maharudrappa) | — |
| mahavir.kasliwal1 | Mahavir Kasliwal(mahavir.kasliwal1) | — |
| mahendra.sharma | Mahendra Pratap Sharma(mahendra.sharma) | — |
| mahesh.ghatage | Mahesh V Ghatage(mahesh.ghatage) | — |
| mahipal.sehrawat | Mahipal Singh Sehrawat(mahipal.sehrawat) | — |
| manan.malhotra | Manan Malhotra(manan.malhotra) | — |
| mandar.limaye | Mandar Mukund Limaye(mandar.limaye) | — |
| mangesh.karanjkar | Mangesh Dilip Karanjkar(mangesh.karanjkar) | — |
| mangesh.shrotey | Mangesh Shrotey(mangesh.shrotey) | — |
| mani.svs | Mani SVS(mani.svs) | — |
| manish.bhargava | Manish Bhargava(manish.bhargava) | — |
| manish.jain | Manish Kumar Jain(manish.jain) | — |
| manish.satyedev | Manish Satyedev(manish.satyedev) | — |
| manish.singhal | Manish Singhal(manish.singhal) | — |
| manisha.jha | Manisha Jha(manisha.jha) | — |
| manoj.prasad | Manoj Kumar Prasad(manoj.prasad) | — |
| manojgowda.d | Manojgowda T D(manojgowda.d) | — |
| manu.manohar | Manu K Manohar(manu.manohar) | — |
| mayank.agarwal1 | Mayank Agarwal(mayank.agarwal1) | — |
| mayank.chouhan | Mayank Singh Chouhan(mayank.chouhan) | — |
| meenaxi.indolia | Meenaxi Indolia(meenaxi.indolia) | — |
| meneksha.g | Meneksha G(meneksha.g) | — |
| miraj.sharma1 | Miraj Sharma(miraj.sharma1) | — |
| mohammad.husain | Mohammad Saad Husain(mohammad.husain) | — |
| waseem.akhtar | Mohammad Waseem Akhtar(waseem.akhtar) | — |
| mafroz | Mohammed Aaqib Afroz(mafroz) | — |
| mohammed.muzaffar | Mohammed Salman Khan Mohammed Muzaffar(mohammed.muzaffar) | — |
| mohd.khan1 | Mohd Gufran khan(mohd.khan1) | — |
| mohd.khan2 | Mohd Raza Khan(mohd.khan2) | — |
| mohit.dikshit1 | Mohit Dikshit(mohit.dikshit1) | — |
| mohit.kumar5 | Mohit Kumar(mohit.kumar5) | — |
| monika.kelaskar | Monika Amol Kelaskar(monika.kelaskar) | — |
| monika.kelaskar1 | Monika Amol Kelaskar(monika.kelaskar1) | — |
| monisha.n | Monisha Natarajan(monisha.n) | — |
| moshe.shamush | Moshe Shamush(moshe.shamush) | — |
| mrigendra.singh | Mrigendra Singh(mrigendra.singh) | — |
| mujahid.shaik | Mujahid Shaik(mujahid.shaik) | — |
| mukesh.singh2 | Mukesh Kumar Singh(mukesh.singh2) | — |
| mukesh.ray | Mukesh Ray(mukesh.ray) | — |
| mukund.shastri | Mukund Narayan Shastri(mukund.shastri) | — |
| nagarathna.kg | Nagarathna K.G(nagarathna.kg) | — |
| nagendra.gupta | Nagendra Kumar Gupta(nagendra.gupta) | — |
| nalini.thiruthani | Nalini Thiruthani(nalini.thiruthani) | — |
| nandan.patil | Nandansing Patil(nandan.patil) | — |
| narayana.dasireddi | Narayana Chowdary Dasireddi(narayana.dasireddi) | — |
| naveen.kumar5 | Naveen Kumar(naveen.kumar5) | — |
| naveen.kovuri | Naveen Kumar Kovuri(naveen.kovuri) | — |
| naveen.mk | Naveen MK(naveen.mk) | — |
| naveen.negi | Naveen Negi(naveen.negi) | — |
| neena.goel | Neena Goel(neena.goel) | — |
| neeraj.gautam | Neeraj Gautam(neeraj.gautam) | — |
| neeraj.jamwal | Neeraj Jamwal(neeraj.jamwal) | — |
| neeraj.kumar4 | Neeraj Kumar(neeraj.kumar4) | — |
| neha.dev | Neha Dev(neha.dev) | — |
| nikhil.pandey | Nikhil Chandra Pandey(nikhil.pandey) | — |
| nikhil.gupta | Nikhil Gupta(nikhil.gupta) | — |
| nikhil.dubal | Nikhil Harendra Dubal(nikhil.dubal) | — |
| nikhil.neema | Nikhil Neema(nikhil.neema) | — |
| nimish.gairola | Nimish Gairola(nimish.gairola) | — |
| nir.porat | Nir Porat(nir.porat) | — |
| nitesh.srivastava | Nitesh Srivastava(nitesh.srivastava) | — |
| nitin.narkhede | Nitin Dnyandeo Narkhede(nitin.narkhede) | — |
| nitin.gupta | Nitin Gupta(nitin.gupta) | — |
| nitin.joshi1 | Nitin Joshi(nitin.joshi1) | — |
| nitin.mishra | Nitin Nand Mishra(nitin.mishra) | — |
| nitin.todi | Nitin Todi(nitin.todi) | — |
| pala.anjaneyulu | Pala Anjaneyulu(pala.anjaneyulu) | — |
| pankaj.durga | Pankaj Durga(pankaj.durga) | — |
| pankaj.jain | Pankaj Jain(pankaj.jain) | — |
| pankaj.kumar4 | Pankaj Kumar(pankaj.kumar4) | — |
| pankaj.kumar7 | Pankaj Kumar(pankaj.kumar7) | — |
| pankaj.nassa | Pankaj Nassa(pankaj.nassa) | — |
| pankaj.sharma | Pankaj Sharma(pankaj.sharma) | — |
| pappu.kumar | Pappu Kumar(pappu.kumar) | — |
| partha.dey | Partha Dey(partha.dey) | — |
| parthasarathi.b | Parthasarathi Biswas(parthasarathi.b) | — |
| parvinder.kumar | Parvinder Kumar(parvinder.kumar) | — |
| pawan.kulkarni | Pawan S Kulkarni(pawan.kulkarni) | — |
| peeyush.sharma1 | Peeyush Sharma(peeyush.sharma1) | — |
| pieter.pabst | Pieter Pabst(pieter.pabst) | — |
| santosh.nayak1 | Pillarisetti Venkata Santosh Nayak(santosh.nayak1) | — |
| piyush.arora | Piyush Arora(piyush.arora) | — |
| piyush.baweja | Piyush Baweja(piyush.baweja) | — |
| poovanna.kt | Poovanna Thimmaiah Kodandera(poovanna.kt) | — |
| prabhakant.sharma | Prabhakant Sharma(prabhakant.sharma) | — |
| prabhat.ranjan | Prabhat .(prabhat.ranjan) | — |
| prabhat.panda | Prabhat Kumar Panda(prabhat.panda) | — |
| prabhu.s | Prabhu Ram.S(prabhu.s) | — |
| pradeep.yadav | Pradeep Yadav(pradeep.yadav) | — |
| pradip.kumar | Pradip Kumar(pradip.kumar) | — |
| prakash.reddy | Prakash Reddy Rangasamudram(prakash.reddy) | — |
| pramod.bs | Pramod BS(pramod.bs) | — |
| pramod.k | Pramod C Jois MN(pramod.k) | — |
| pramod.jadhav | Pramod Chandrakant Jadhav(pramod.jadhav) | — |
| pramod.yadav1 | Pramod Kumar Yadav(pramod.yadav1) | — |
| prasanna.c1 | Prasanna C(prasanna.c1) | — |
| prashant.acharya | Prashant Acharya(prashant.acharya) | — |
| prashant.shandilya | Prashant Mukund Shandilya(prashant.shandilya) | — |
| prashant.pandey | Prashant Pandey(prashant.pandey) | — |
| prashant.pankaj | Prashant Pankaj(prashant.pankaj) | — |
| prashant.prabhakar | Prashant Prabhakar(prashant.prabhakar) | — |
| prasuna.v | Prasuna V Kaluguri(prasuna.v) | — |
| pratapaditya.h | Pratapaditya Halder(pratapaditya.h) | — |
| prema.vibhute | Prema V Vibhute(prema.vibhute) | — |
| pritam.kumar | Pritam Kumar(pritam.kumar) | — |
| priya.gupta | Priya Gupta(priya.gupta) | — |
| protim.bhattacharya | Protim Bhattacharya(protim.bhattacharya) | — |
| puneet.bhargava | Puneet Bhargava(puneet.bhargava) | — |
| puneet.chopra | Puneet Chopra(puneet.chopra) | — |
| puneet.singh | Puneet Singh(puneet.singh) | — |
| puneet.singh2 | Puneet Singh(puneet.singh2) | — |
| rachna.gupta | Rachna Gupta(rachna.gupta) | — |
| bonthala.murthy | Radha Krishna Murthy Bonthala(bonthala.murthy) | — |
| rdimatz | Rafael Adolfo Dimatz(rdimatz) | — |
| rservin | Rafael Villagra Servin(rservin) | — |
| raghavendra.k3 | Raghavendra Kurukunda(raghavendra.k3) | — |
| raghu.v | Raghu B V(raghu.v) | — |
| rahul.gauba | Rahul Gauba(rahul.gauba) | — |
| rahul.patil | Rahul Patil(rahul.patil) | — |
| rahul.prasher | Rahul Prasher(rahul.prasher) | — |
| rahul.raj | Rahul Raj(rahul.raj) | — |
| rahul.sharma3 | Rahul Sharma(rahul.sharma3) | — |
| rahul.tiwari | Rahul Tiwari(rahul.tiwari) | — |
| rais.mohammad1 | Rais Mohammad(rais.mohammad1) | — |
| raj.paka | Raj Kumar Paka(raj.paka) | — |
| raj.patel | Raj Sureshchandra Patel(raj.patel) | — |
| rajan.saini | Rajan Saini(rajan.saini) | — |
| rajan.singhal | Rajan Singhal(rajan.singhal) | — |
| rajat.dayal | Rajat Dayal(rajat.dayal) | — |
| rajeev.jha | Rajeev Jha(rajeev.jha) | — |
| rajeev.kumar | Rajeev Kumar(rajeev.kumar) | — |
| rajendra.thakur | Rajendra M Thakur(rajendra.thakur) | — |
| rajesh.fondekar | Rajesh Hari Pai Fondekar(rajesh.fondekar) | — |
| rajesh.santhalingam | Rajesh Santhalingam(rajesh.santhalingam) | — |
| rajeshwar.dangi | Rajeshwar Dangi(rajeshwar.dangi) | — |
| rajiv.gokhale | Rajiv Prabhakar Gokhale(rajiv.gokhale) | — |
| rajiv.sharma | Rajiv Sharma(rajiv.sharma) | — |
| rakesh.thakur | Rakesh Kumar(rakesh.thakur) | — |
| rakesh.r | Rakesh Ramakrishnan(rakesh.r) | — |
| raman.sharma | Raman Kumar Sharma(raman.sharma) | — |
| ramesh.kandari | Ramesh Singh Kandari(ramesh.kandari) | — |
| ranjith.kumar | Ranjith Kumar(ranjith.kumar) | — |
| ranvirsinh.gohil | Ranvirsinh Dadubha Gohil(ranvirsinh.gohil) | — |
| rashim.pathak | Rashim Pathak(rashim.pathak) | — |
| rashmi.gupta | Rashmi Gupta(rashmi.gupta) | — |
| ravi.shankar3 | Ravi Shankar(ravi.shankar3) | — |
| ravi.shankar1 | Ravi Shankar(ravi.shankar1) | — |
| ravi.srivastaw | Ravi Srivastaw(ravi.srivastaw) | — |
| ravichandra.k | Ravichandra Kenchappa(ravichandra.k) | — |
| ravikumar.v | Ravikumar V(ravikumar.v) | — |
| ravi.kg | Ravikumara K G(ravi.kg) | — |
| ravinder.luthra | Ravinder Luthra(ravinder.luthra) | — |
| ravindra.dumpa | Ravindra Reddy Dumpa(ravindra.dumpa) | — |
| reddi.rao | Reddi Eswara Rao(reddi.rao) | — |
| rekha.yadav | Rekha Yadav(rekha.yadav) | — |
| richa.chhabra | Richa Chhabra(richa.chhabra) | — |
| rishabh.gupta1 | Rishabh Gupta(rishabh.gupta1) | — |
| rishikanta.das | Rishikanta Das(rishikanta.das) | — |
| rishikesh.raj | Rishikesh Raj(rishikesh.raj) | — |
| ritesh.garg | Ritesh Garg(ritesh.garg) | — |
| ritu.solanki | Ritu Solanki(ritu.solanki) | — |
| rohit.jaiswal1 | Rohit Jaiswal(rohit.jaiswal1) | — |
| rupesh.khandekar1 | Rupesh Baban Khandekar(rupesh.khandekar1) | — |
| rutuja.sarode | Rutuja Sachin Sarode(rutuja.sarode) | — |
| sachin.sankanagoudar | Sachin Sankanagoudar(sachin.sankanagoudar) | — |
| sachin.saraf | Sachin Saraf(sachin.saraf) | — |
| sachin.saxena | Sachin Saxena(sachin.saxena) | — |
| sachin.trivedi | Sachin Trivedi(sachin.trivedi) | — |
| Sagun.singh | Sagun Pratap Singh(Sagun.singh) | — |
| Saikat.mitra | Saikat Mitra(Saikat.mitra) | — |
| sairam.d | Sairam Dharmaraju(sairam.d) | — |
| sambasivaiah.bodugu | Sambasivaiah Bodugu(sambasivaiah.bodugu) | — |
| sandeep.yadav | Sandeep Kumar Yadav(sandeep.yadav) | — |
| sandeep.munde | Sandeep Munde(sandeep.munde) | — |
| sanjay.madhu | Sanjay Amritlal Madhu(sanjay.madhu) | — |
| sanjay.dudeja | Sanjay Kumar Dudeja(sanjay.dudeja) | — |
| sanjay.mahadik | Sanjay Mahadik(sanjay.mahadik) | — |
| sanjay.t | Sanjay T(sanjay.t) | — |
| sanjeev.kohli | Sanjeev Kohli(sanjeev.kohli) | — |
| sanjeev.prakash | Sanjeev Prakash(sanjeev.prakash) | — |
| sanjiv.patankar | Sanjiv Anant Patankar(sanjiv.patankar) | — |
| sankara.natarajan | Sankara Narayanan Natarajan(sankara.natarajan) | — |
| santosh.bandaru | Santhosh Kumar Bandaru(santosh.bandaru) | — |
| santhosh.m1 | Santhosh Madurai(santhosh.m1) | — |
| shaddad | Santiago Javier Haddad(shaddad) | — |
| santosh.jain1 | Santosh Kumar Jain(santosh.jain1) | — |
| santosh.mk | Santosh Kumar Mulayanil Karunakaran(santosh.mk) | — |
| santosh.panigrahi | Santosh Panigrahi(santosh.panigrahi) | — |
| Santosh.Yadav | Santosh Yadav(Santosh.Yadav) | — |
| santoshi.tripathi | Santoshi Ved Tripathi(santoshi.tripathi) | — |
| sanyam.singhal1 | Sanyam Singhal(sanyam.singhal1) | — |
| Sarfaraz.khan | Sarfaraz Rafique Khan(Sarfaraz.khan) | — |
| sarthak.samal | Sarthak Samal(sarthak.samal) | — |
| tamilarasu.s | Sasikumar Tamilarasu(tamilarasu.s) | — |
| sathish.kumar | Sathish Kumar(sathish.kumar) | — |
| satinder.sokhey | Satinderpal Singh Sokhey(satinder.sokhey) | — |
| satish.pathuri | Satish Pathuri(satish.pathuri) | — |
| satyajit.patnaik | Satyajit Patnaik(satyajit.patnaik) | — |
| saurabh.bansal1 | Saurabh Bansal(saurabh.bansal1) | — |
| saurabh.sharma1 | Saurabh Sharma(saurabh.sharma1) | — |
| sawan.padhi1 | Sawan Kumar Padhi(sawan.padhi1) | — |
| sawan.sharma | Sawan Sharma(sawan.sharma) | — |
| senthil.k | Senthil K(senthil.k) | — |
| shadaksharayya.ha | Shadaksharayya Aravind Hiremath(shadaksharayya.ha) | — |
| shaik.munni | Shaik Munni(shaik.munni) | — |
| shailendra.p1 | Shailendra Pokhriyal(shailendra.p1) | — |
| shailendra_singh | Shailendra Singh(shailendra_singh) | — |
| shaju.kakkara | Shaju Kakkara(shaju.kakkara) | — |
| shallu.machal | Shallu .(shallu.machal) | — |
| shantanu.patra | Shantanu Patra(shantanu.patra) | — |
| sharad.khambe1 | Sharad Maruti Khambe(sharad.khambe1) | — |
| shashank.kapila | Shashank Kapila(shashank.kapila) | — |
| sherriff.nurudeen | Sherriff Olayemi Nurudeen(sherriff.nurudeen) | — |
| shikha.arora | Shikha Arora(shikha.arora) | — |
| shival.gupta | Shival Gupta(shival.gupta) | — |
| shivam.verma | Shivam Verma(shivam.verma) | — |
| shivam.acharya | Shivam Vijay Acharya(shivam.acharya) | — |
| shivangi.maheshwari | Shivangi Maheshwari(shivangi.maheshwari) | — |
| shivani1 | Shivani .(shivani1) | — |
| shivansh.saini1 | Shivansh A Saini(shivansh.saini1) | — |
| shobha.sp | Shobha S.P(shobha.sp) | — |
| shrikant.desai | Shrikant G Mutalik Desai(shrikant.desai) | — |
| shubha.r | Shubha R(shubha.r) | — |
| silvi.sinha | Silvi Sinha(silvi.sinha) | — |
| sivakumar.a | Sivakumar A(sivakumar.a) | — |
| faiyaz.ms | SM Faiyaz(faiyaz.ms) | — |
| sneha.divakar | Sneha Divakar(sneha.divakar) | — |
| sohham.choudhuri | Sohham Choudhuri(sohham.choudhuri) | — |
| sophia.dalal | Sophia Dalal(sophia.dalal) | — |
| soumya.deshbhandari | Soumya Deshbhandari(soumya.deshbhandari) | — |
| sreevathsa.r1 | Sreevathsa R(sreevathsa.r1) | — |
| sridhar.gopalan | Sridhar Gopalan(sridhar.gopalan) | — |
| srinivas.nidugondi | Srinivas Nidugondi(srinivas.nidugondi) | — |
| srinivasan.d | Srinivasan Dhakashinamurthy(srinivasan.d) | — |
| srinivasan.n1 | Srinivasan N A(srinivasan.n1) | — |
| subhash | Subhash J(subhash) | — |
| subhash.j | Subhash J(subhash.j) | — |
| subhash.kumar1 | Subhash Kumar(subhash.kumar1) | — |
| subin.panicker | Subin Panicker(subin.panicker) | — |
| subramanian.a | Subramanian Ananthakrishnan(subramanian.a) | — |
| subrat.tripathy | Subrat Kumar Tripathy(subrat.tripathy) | — |
| suchitra.pattnaik | Suchitra Pattnaik(suchitra.pattnaik) | — |
| Sudhakar.Bhat1 | Sudhakar Bhat(Sudhakar.Bhat1) | — |
| sudhakar.r | Sudhakar R(sudhakar.r) | — |
| sudipt.kumar | Sudipt Kumar(sudipt.kumar) | — |
| Sumalatha.k | Sumalatha chamballi krishnamurthy(Sumalatha.k) | — |
| sumit.choudhary2 | Sumit Kumar Choudhary(sumit.choudhary2) | — |
| sumit.tapadia | Sumit Tapadia(sumit.tapadia) | — |
| Sunil.gupta1 | Sunil Gupta(Sunil.gupta1) | — |
| suraj.singh2 | Suraj Pratap Singh(suraj.singh2) | — |
| surbhi.garg | Surbhi Garg Goel(surbhi.garg) | — |
| surya.yadav | Surya Prakash Yadav(surya.yadav) | — |
| suryanarayanan.k | Suryanarayanan K(suryanarayanan.k) | — |
| sushil.sharma | Sushil Kumar Sharma(sushil.sharma) | — |
| susil.panda | Susil Prasad Panda(susil.panda) | — |
| swagata.acharyya1 | Swagata Acharyya(swagata.acharyya1) | — |
| swamynathan.ar | Swamynathan .(swamynathan.ar) | — |
| swapnil.shah | Swapnil Shah(swapnil.shah) | — |
| swarnadeep.m | Swarnadeep Mukherjee(swarnadeep.m) | — |
| husain.hamid | Syed Husain Hamid(husain.hamid) | — |
| syed.akhtar | Syed Zohaib Akhtar(syed.akhtar) | — |
| taj.ahmed | Taj Ahmed(taj.ahmed) | — |
| tanveer.mahmood | Tanveer Mahmood M(tanveer.mahmood) | — |
| tanwistha.gope | Tanwistha Gope(tanwistha.gope) | — |
| tarun.arora | Tarun Arora(tarun.arora) | — |
| tarun.mann1 | Tarun Kumar Mann(tarun.mann1) | — |
| tarun.rokkam | Tarun Kumar Rokkam(tarun.rokkam) | — |
| taslim.pathan | Taslim Arif Pathan(taslim.pathan) | — |
| tayo.olanrewaju | Tayo Adebola Olanrewaju(tayo.olanrewaju) | — |
| tejas.dash | Tejas Ranjan Dash(tejas.dash) | — |
| thiyagu.d | Thiyagu D(thiyagu.d) | — |
| tushar.agarwal2 | Tushar Agarwal(tushar.agarwal2) | — |
| vamsi.kollipara | Vamsi Krishna Kollipara(vamsi.kollipara) | — |
| vatsal.trivedi | Vatsal Trivedi(vatsal.trivedi) | — |
| ved.agarwal | Ved Prakash agarwal(ved.agarwal) | — |
| ved.sharma | Ved Prakash Sharma(ved.sharma) | — |
| veerat.kulkarni | Veerat Sunil Kulkarni(veerat.kulkarni) | — |
| venkatanarayana.v1 | Venkatanarayana Vudugundla(venkatanarayana.v1) | — |
| venu.gupta | Venu Gupta(venu.gupta) | — |
| vibhor.mathur | Vibhor Mathur(vibhor.mathur) | — |
| Vidya.ingale | Vidya Pundlik Ingale(Vidya.ingale) | — |
| vignesh.d | Vignesh D(vignesh.d) | — |
| vijay.tripathi | Vijay Anand Tripathi(vijay.tripathi) | — |
| Vijay.kankane | Vijay Kankane(Vijay.kankane) | — |
| vijay.kumar1 | Vijay Kumar(vijay.kumar1) | — |
| vijay.choudhary | Vijay Shankar Choudhary(vijay.choudhary) | — |
| vijaya.yellu | Vijaya Sena Reddy Yellu(vijaya.yellu) | — |
| vikas.srivastava2 | Vikas Kumar Srivastava(vikas.srivastava2) | — |
| vikas.srivastav | Vikas Srivastav(vikas.srivastav) | — |
| vikas.tiwari1 | Vikas Tiwari(vikas.tiwari1) | — |
| vikash.gupta | Vikash Gupta(vikash.gupta) | — |
| vimal.sethia | Vimal Sethia(vimal.sethia) | — |
| vinay.kumar | Vinay Kumar(vinay.kumar) | — |
| vinay.upadhyay | Vinay Kumar Upadhyay(vinay.upadhyay) | — |
| vinod.saini | Vinod Kumar Saini(vinod.saini) | — |
| vipan.kumar | Vipan Kumar(vipan.kumar) | — |
| vishal.kumar4 | Vishal Kumar(vishal.kumar4) | — |
| vishal.sharma1 | Vishal Sharma(vishal.sharma1) | — |
| vishal.yadav | Vishal Yadav(vishal.yadav) | — |
| vishant.kumar | Vishant Kumar(vishant.kumar) | — |
| vishu.arora | Vishu Arora(vishu.arora) | — |
| viswanatha.s | Viswanatha Reddy Settipalli(viswanatha.s) | — |
| vivek.chakravarti | Vivek Chakravarti(vivek.chakravarti) | — |
| vivek.gauraw | Vivek Gauraw(vivek.gauraw) | — |
| vivek.verma | Vivek Verma(vivek.verma) | — |
| jens.voigt | Voigt Jens(jens.voigt) | — |
| wahid.shaikh | Wahid Akhter Shaikh(wahid.shaikh) | — |
| yagyawal.thakur | Yagyawal Singh Thakur(yagyawal.thakur) | — |
| yaniv.koren | Yaniv Koren(yaniv.koren) | — |
| yashwant.singh | Yashwant Singh(yashwant.singh) | — |
| yogesh.ahire | Yogesh Anna Ahire(yogesh.ahire) | — |
| yogesh.chugh1 | Yogesh Chugh(yogesh.chugh1) | — |
| yogesh.keshari | Yogesh Kumar Keshari(yogesh.keshari) | — |
| yossi.menashe | Yossi Menashe(yossi.menashe) | — |
| yuvrajsinh.chauhan | Yuvrajsinh Dolatsinh Chauhan(yuvrajsinh.chauhan) | — |
| zakir.n1 | Zakir Hussain N(zakir.n1) | — |

#### select: RFR #:

| Value | Label | Option id |
| --- | --- | --- |
| — | — | — |
| 1 | 1 | — |
| 2 | 2 | — |
| 3 | 3 | — |
| 4 | 4 | — |
| 5 | 5 | — |
| 6 | 6 | — |
| 7 | 7 | — |
| 8 | 8 | — |
| 9 | 9 | — |
| 10 | 10 | — |
| 11 | 11 | — |
| 12 | 12 | — |
| 13 | 13 | — |
| 14 | 14 | — |
| 15 | 15 | — |
| 16 | 16 | — |
| 17 | 17 | — |
| 18 | 18 | — |
| 19 | 19 | — |
| 20 | 20 | — |
| 21 | 21 | — |
| 22 | 22 | — |
| 23 | 23 | — |
| 24 | 24 | — |
| 25 | 25 | — |
| 26 | 26 | — |
| 27 | 27 | — |
| 28 | 28 | — |
| 29 | 29 | — |
| 30 | 30 | — |
| 31 | 31 | — |
| 32 | 32 | — |
| 33 | 33 | — |
| 34 | 34 | — |
| 35 | 35 | — |
| 36 | 36 | — |
| 37 | 37 | — |
| 38 | 38 | — |
| 39 | 39 | — |
| 40 | 40 | — |
| 41 | 41 | — |
| 42 | 42 | — |
| 43 | 43 | — |
| 44 | 44 | — |
| 45 | 45 | — |
| 46 | 46 | — |
| 47 | 47 | — |
| 48 | 48 | — |
| 49 | 49 | — |
| 50 | 50 | — |
| 51 | 51 | — |
| 52 | 52 | — |
| 53 | 53 | — |
| 54 | 54 | — |
| 55 | 55 | — |
| 56 | 56 | — |
| 57 | 57 | — |
| 58 | 58 | — |
| 59 | 59 | — |
| 60 | 60 | — |
| 61 | 61 | — |
| 62 | 62 | — |
| 63 | 63 | — |
| 64 | 64 | — |
| 65 | 65 | — |
| 66 | 66 | — |
| 67 | 67 | — |
| 68 | 68 | — |
| 69 | 69 | — |
| 70 | 70 | — |
| 71 | 71 | — |
| 72 | 72 | — |
| 73 | 73 | — |
| 74 | 74 | — |
| 75 | 75 | — |
| 76 | 76 | — |
| 77 | 77 | — |
| 78 | 78 | — |
| 79 | 79 | — |
| 80 | 80 | — |
| 81 | 81 | — |
| 82 | 82 | — |
| 83 | 83 | — |
| 84 | 84 | — |
| 85 | 85 | — |
| 86 | 86 | — |
| 87 | 87 | — |
| 88 | 88 | — |
| 89 | 89 | — |
| 90 | 90 | — |
| 91 | 91 | — |
| 92 | 92 | — |
| 93 | 93 | — |
| 94 | 94 | — |
| 95 | 95 | — |
| 96 | 96 | — |
| 97 | 97 | — |
| 98 | 98 | — |
| 99 | 99 | — |
| 100 | 100 | — |
| 101 | 101 | — |
| 102 | 102 | — |
| 103 | 103 | — |
| 104 | 104 | — |
| 105 | 105 | — |
| 106 | 106 | — |
| 107 | 107 | — |
| 108 | 108 | — |
| 109 | 109 | — |
| 110 | 110 | — |
| 111 | 111 | — |
| 112 | 112 | — |
| 113 | 113 | — |
| 114 | 114 | — |
| 115 | 115 | — |
| 116 | 116 | — |
| 117 | 117 | — |
| 118 | 118 | — |
| 119 | 119 | — |
| 120 | 120 | — |
| 121 | 121 | — |
| 122 | 122 | — |
| 123 | 123 | — |
| 124 | 124 | — |
| 125 | 125 | — |
| 126 | 126 | — |
| 127 | 127 | — |
| 128 | 128 | — |
| 129 | 129 | — |
| 130 | 130 | — |
| 131 | 131 | — |
| 132 | 132 | — |
| 133 | 133 | — |
| 134 | 134 | — |
| 135 | 135 | — |
| 136 | 136 | — |
| 137 | 137 | — |
| 138 | 138 | — |
| 139 | 139 | — |
| 140 | 140 | — |
| 141 | 141 | — |
| 142 | 142 | — |
| 143 | 143 | — |
| 144 | 144 | — |
| 145 | 145 | — |
| 146 | 146 | — |
| 147 | 147 | — |
| 148 | 148 | — |
| 149 | 149 | — |
| 150 | 150 | — |
| 151 | 151 | — |
| 152 | 152 | — |
| 153 | 153 | — |
| 154 | 154 | — |
| 155 | 155 | — |
| 156 | 156 | — |
| 157 | 157 | — |
| 158 | 158 | — |
| 159 | 159 | — |
| 160 | 160 | — |
| 161 | 161 | — |
| 162 | 162 | — |
| 163 | 163 | — |
| 164 | 164 | — |
| 165 | 165 | — |
| 166 | 166 | — |
| 167 | 167 | — |
| 168 | 168 | — |
| 169 | 169 | — |
| 170 | 170 | — |
| 171 | 171 | — |
| 172 | 172 | — |
| 173 | 173 | — |
| 174 | 174 | — |
| 175 | 175 | — |
| 176 | 176 | — |
| 177 | 177 | — |
| 178 | 178 | — |
| 179 | 179 | — |
| 180 | 180 | — |
| 181 | 181 | — |
| 182 | 182 | — |
| 183 | 183 | — |
| 184 | 184 | — |
| 185 | 185 | — |
| 186 | 186 | — |
| 187 | 187 | — |
| 188 | 188 | — |
| 189 | 189 | — |
| 190 | 190 | — |
| 191 | 191 | — |
| 192 | 192 | — |
| 193 | 193 | — |
| 194 | 194 | — |
| 195 | 195 | — |
| 196 | 196 | — |
| 197 | 197 | — |
| 198 | 198 | — |
| 199 | 199 | — |
| 200 | 200 | — |
| 201 | 201 | — |
| 202 | 202 | — |
| 203 | 203 | — |
| 204 | 204 | — |
| 205 | 205 | — |
| 206 | 206 | — |
| 207 | 207 | — |
| 208 | 208 | — |
| 209 | 209 | — |
| 210 | 210 | — |
| 211 | 211 | — |
| 212 | 212 | — |
| 213 | 213 | — |
| 214 | 214 | — |
| 215 | 215 | — |
| 216 | 216 | — |
| 217 | 217 | — |
| 218 | 218 | — |
| 219 | 219 | — |
| 220 | 220 | — |
| 221 | 221 | — |
| 222 | 222 | — |
| 223 | 223 | — |
| 224 | 224 | — |
| 225 | 225 | — |
| 226 | 226 | — |
| 227 | 227 | — |
| 228 | 228 | — |
| 229 | 229 | — |
| 230 | 230 | — |
| 231 | 231 | — |
| 232 | 232 | — |
| 233 | 233 | — |
| 234 | 234 | — |
| 235 | 235 | — |
| 236 | 236 | — |
| 237 | 237 | — |
| 238 | 238 | — |
| 239 | 239 | — |
| 240 | 240 | — |
| 241 | 241 | — |
| 242 | 242 | — |
| 243 | 243 | — |
| 244 | 244 | — |
| 245 | 245 | — |
| 246 | 246 | — |
| 247 | 247 | — |
| 248 | 248 | — |
| 249 | 249 | — |
| 250 | 250 | — |
| 251 | 251 | — |
| 252 | 252 | — |
| 253 | 253 | — |
| 254 | 254 | — |
| 255 | 255 | — |
| 256 | 256 | — |
| 257 | 257 | — |
| 258 | 258 | — |
| 259 | 259 | — |
| 260 | 260 | — |
| 261 | 261 | — |
| 262 | 262 | — |
| 263 | 263 | — |
| 264 | 264 | — |
| 265 | 265 | — |
| 266 | 266 | — |
| 267 | 267 | — |
| 268 | 268 | — |
| 269 | 269 | — |
| 270 | 270 | — |
| 271 | 271 | — |
| 272 | 272 | — |
| 273 | 273 | — |
| 274 | 274 | — |
| 275 | 275 | — |
| 276 | 276 | — |
| 277 | 277 | — |
| 278 | 278 | — |
| 279 | 279 | — |
| 280 | 280 | — |
| 281 | 281 | — |
| 282 | 282 | — |
| 283 | 283 | — |
| 284 | 284 | — |
| 285 | 285 | — |
| 286 | 286 | — |
| 287 | 287 | — |
| 288 | 288 | — |
| 289 | 289 | — |
| 290 | 290 | — |
| 291 | 291 | — |
| 292 | 292 | — |
| 293 | 293 | — |
| 294 | 294 | — |
| 295 | 295 | — |
| 296 | 296 | — |
| 297 | 297 | — |
| 298 | 298 | — |
| 299 | 299 | — |
| 300 | 300 | — |
| 301 | 301 | — |
| 302 | 302 | — |
| 303 | 303 | — |
| 304 | 304 | — |
| 305 | 305 | — |
| 306 | 306 | — |
| 307 | 307 | — |
| 308 | 308 | — |
| 309 | 309 | — |
| 310 | 310 | — |
| 311 | 311 | — |
| 312 | 312 | — |
| 313 | 313 | — |
| 314 | 314 | — |
| 315 | 315 | — |
| 316 | 316 | — |
| 317 | 317 | — |
| 318 | 318 | — |
| 319 | 319 | — |
| 320 | 320 | — |
| 321 | 321 | — |
| 322 | 322 | — |
| 323 | 323 | — |
| 324 | 324 | — |
| 325 | 325 | — |
| 326 | 326 | — |
| 327 | 327 | — |
| 328 | 328 | — |
| 329 | 329 | — |
| 330 | 330 | — |
| 331 | 331 | — |
| 332 | 332 | — |
| 333 | 333 | — |
| 334 | 334 | — |
| 335 | 335 | — |
| 336 | 336 | — |
| 337 | 337 | — |
| 338 | 338 | — |
| 339 | 339 | — |
| 340 | 340 | — |
| 341 | 341 | — |
| 342 | 342 | — |
| 343 | 343 | — |
| 344 | 344 | — |
| 345 | 345 | — |
| 346 | 346 | — |
| 347 | 347 | — |
| 348 | 348 | — |
| 349 | 349 | — |
| 350 | 350 | — |
| 351 | 351 | — |
| 352 | 352 | — |
| 353 | 353 | — |
| 354 | 354 | — |
| 355 | 355 | — |
| 356 | 356 | — |
| 357 | 357 | — |
| 358 | 358 | — |
| 359 | 359 | — |
| 360 | 360 | — |
| 361 | 361 | — |
| 362 | 362 | — |
| 363 | 363 | — |
| 364 | 364 | — |
| 365 | 365 | — |
| 366 | 366 | — |
| 367 | 367 | — |
| 368 | 368 | — |
| 369 | 369 | — |
| 370 | 370 | — |
| 371 | 371 | — |
| 372 | 372 | — |
| 373 | 373 | — |
| 374 | 374 | — |
| 375 | 375 | — |
| 376 | 376 | — |
| 377 | 377 | — |
| 378 | 378 | — |
| 379 | 379 | — |
| 380 | 380 | — |
| 381 | 381 | — |
| 382 | 382 | — |
| 383 | 383 | — |
| 384 | 384 | — |
| 385 | 385 | — |
| 386 | 386 | — |
| 387 | 387 | — |
| 388 | 388 | — |
| 389 | 389 | — |
| 390 | 390 | — |
| 391 | 391 | — |
| 392 | 392 | — |
| 393 | 393 | — |
| 394 | 394 | — |
| 395 | 395 | — |
| 396 | 396 | — |
| 397 | 397 | — |
| 398 | 398 | — |
| 399 | 399 | — |
| 400 | 400 | — |
| 401 | 401 | — |
| 402 | 402 | — |
| 403 | 403 | — |
| 404 | 404 | — |
| 405 | 405 | — |
| 406 | 406 | — |
| 407 | 407 | — |
| 408 | 408 | — |
| 409 | 409 | — |
| 410 | 410 | — |
| 411 | 411 | — |
| 412 | 412 | — |
| 413 | 413 | — |
| 414 | 414 | — |
| 415 | 415 | — |
| 416 | 416 | — |
| 417 | 417 | — |
| 418 | 418 | — |
| 419 | 419 | — |
| 420 | 420 | — |
| 421 | 421 | — |
| 422 | 422 | — |
| 423 | 423 | — |
| 424 | 424 | — |
| 425 | 425 | — |
| 426 | 426 | — |
| 427 | 427 | — |
| 428 | 428 | — |
| 429 | 429 | — |
| 430 | 430 | — |
| 431 | 431 | — |
| 432 | 432 | — |
| 433 | 433 | — |
| 434 | 434 | — |
| 435 | 435 | — |
| 436 | 436 | — |
| 437 | 437 | — |
| 438 | 438 | — |
| 439 | 439 | — |
| 440 | 440 | — |
| 441 | 441 | — |
| 442 | 442 | — |
| 443 | 443 | — |
| 444 | 444 | — |
| 445 | 445 | — |
| 446 | 446 | — |
| 447 | 447 | — |
| 448 | 448 | — |
| 449 | 449 | — |
| 450 | 450 | — |
| 451 | 451 | — |
| 452 | 452 | — |
| 453 | 453 | — |
| 454 | 454 | — |
| 455 | 455 | — |
| 456 | 456 | — |
| 457 | 457 | — |
| 458 | 458 | — |
| 459 | 459 | — |
| 460 | 460 | — |
| 461 | 461 | — |
| 462 | 462 | — |
| 463 | 463 | — |
| 464 | 464 | — |
| 465 | 465 | — |
| 466 | 466 | — |
| 467 | 467 | — |
| 468 | 468 | — |
| 469 | 469 | — |
| 470 | 470 | — |
| 471 | 471 | — |
| 472 | 472 | — |
| 473 | 473 | — |
| 474 | 474 | — |
| 475 | 475 | — |
| 476 | 476 | — |
| 477 | 477 | — |
| 478 | 478 | — |
| 479 | 479 | — |
| 480 | 480 | — |
| 481 | 481 | — |
| 482 | 482 | — |
| 483 | 483 | — |
| 484 | 484 | — |
| 485 | 485 | — |
| 486 | 486 | — |
| 487 | 487 | — |
| 488 | 488 | — |
| 489 | 489 | — |
| 490 | 490 | — |
| 491 | 491 | — |
| 492 | 492 | — |
| 493 | 493 | — |
| 494 | 494 | — |
| 495 | 495 | — |
| 496 | 496 | — |
| 497 | 497 | — |
| 498 | 498 | — |
| 499 | 499 | — |
| 500 | 500 | — |
| 501 | 501 | — |
| 502 | 502 | — |
| 503 | 503 | — |
| 504 | 504 | — |
| 505 | 505 | — |
| 506 | 506 | — |
| 507 | 507 | — |
| 508 | 508 | — |
| 509 | 509 | — |
| 510 | 510 | — |
| 511 | 511 | — |
| 512 | 512 | — |
| 513 | 513 | — |
| 514 | 514 | — |
| 515 | 515 | — |
| 516 | 516 | — |
| 517 | 517 | — |
| 518 | 518 | — |
| 519 | 519 | — |
| 520 | 520 | — |
| 521 | 521 | — |
| 522 | 522 | — |
| 523 | 523 | — |
| 524 | 524 | — |
| 525 | 525 | — |
| 526 | 526 | — |
| 527 | 527 | — |
| 528 | 528 | — |
| 529 | 529 | — |
| 530 | 530 | — |
| 531 | 531 | — |
| 532 | 532 | — |
| 533 | 533 | — |
| 534 | 534 | — |
| 535 | 535 | — |
| 536 | 536 | — |
| 537 | 537 | — |
| 538 | 538 | — |
| 539 | 539 | — |
| 540 | 540 | — |
| 541 | 541 | — |
| 542 | 542 | — |
| 543 | 543 | — |
| 544 | 544 | — |
| 545 | 545 | — |
| 546 | 546 | — |
| 547 | 547 | — |
| 548 | 548 | — |
| 549 | 549 | — |
| 550 | 550 | — |
| 551 | 551 | — |
| 552 | 552 | — |
| 553 | 553 | — |
| 554 | 554 | — |
| 555 | 555 | — |
| 556 | 556 | — |
| 557 | 557 | — |
| 558 | 558 | — |
| 559 | 559 | — |
| 560 | 560 | — |
| 561 | 561 | — |
| 562 | 562 | — |
| 563 | 563 | — |
| 564 | 564 | — |
| 565 | 565 | — |
| 566 | 566 | — |
| 567 | 567 | — |
| 568 | 568 | — |
| 569 | 569 | — |
| 570 | 570 | — |
| 571 | 571 | — |
| 572 | 572 | — |
| 573 | 573 | — |
| 574 | 574 | — |
| 575 | 575 | — |
| 576 | 576 | — |
| 577 | 577 | — |
| 578 | 578 | — |
| 579 | 579 | — |
| 580 | 580 | — |
| 581 | 581 | — |
| 582 | 582 | — |
| 583 | 583 | — |
| 584 | 584 | — |
| 585 | 585 | — |
| 586 | 586 | — |
| 587 | 587 | — |
| 588 | 588 | — |
| 589 | 589 | — |
| 590 | 590 | — |
| 591 | 591 | — |
| 592 | 592 | — |
| 593 | 593 | — |
| 594 | 594 | — |
| 595 | 595 | — |
| 596 | 596 | — |
| 597 | 597 | — |
| 598 | 598 | — |
| 599 | 599 | — |
| 600 | 600 | — |
| 601 | 601 | — |
| 602 | 602 | — |
| 603 | 603 | — |
| 604 | 604 | — |
| 605 | 605 | — |
| 606 | 606 | — |
| 607 | 607 | — |
| 608 | 608 | — |
| 609 | 609 | — |
| 610 | 610 | — |
| 611 | 611 | — |
| 612 | 612 | — |
| 613 | 613 | — |
| 614 | 614 | — |
| 615 | 615 | — |
| 616 | 616 | — |
| 617 | 617 | — |
| 618 | 618 | — |
| 619 | 619 | — |
| 620 | 620 | — |
| 621 | 621 | — |
| 622 | 622 | — |
| 623 | 623 | — |
| 624 | 624 | — |
| 625 | 625 | — |
| 626 | 626 | — |
| 627 | 627 | — |
| 628 | 628 | — |
| 629 | 629 | — |
| 630 | 630 | — |
| 631 | 631 | — |
| 632 | 632 | — |
| 633 | 633 | — |
| 634 | 634 | — |
| 635 | 635 | — |
| 636 | 636 | — |
| 637 | 637 | — |
| 638 | 638 | — |
| 639 | 639 | — |
| 640 | 640 | — |
| 641 | 641 | — |
| 642 | 642 | — |
| 643 | 643 | — |
| 644 | 644 | — |
| 645 | 645 | — |
| 646 | 646 | — |
| 647 | 647 | — |
| 648 | 648 | — |
| 649 | 649 | — |
| 650 | 650 | — |
| 651 | 651 | — |
| 652 | 652 | — |
| 653 | 653 | — |
| 654 | 654 | — |
| 655 | 655 | — |
| 656 | 656 | — |
| 657 | 657 | — |
| 658 | 658 | — |
| 659 | 659 | — |
| 660 | 660 | — |
| 661 | 661 | — |
| 662 | 662 | — |
| 663 | 663 | — |
| 664 | 664 | — |
| 665 | 665 | — |
| 666 | 666 | — |
| 667 | 667 | — |
| 668 | 668 | — |
| 669 | 669 | — |
| 670 | 670 | — |
| 671 | 671 | — |
| 672 | 672 | — |
| 673 | 673 | — |
| 674 | 674 | — |
| 675 | 675 | — |
| 676 | 676 | — |
| 677 | 677 | — |
| 678 | 678 | — |
| 679 | 679 | — |
| 680 | 680 | — |
| 681 | 681 | — |
| 682 | 682 | — |
| 683 | 683 | — |
| 684 | 684 | — |
| 685 | 685 | — |
| 686 | 686 | — |
| 687 | 687 | — |
| 688 | 688 | — |
| 689 | 689 | — |
| 690 | 690 | — |
| 691 | 691 | — |
| 692 | 692 | — |
| 693 | 693 | — |
| 694 | 694 | — |
| 695 | 695 | — |
| 696 | 696 | — |
| 697 | 697 | — |
| 698 | 698 | — |
| 699 | 699 | — |
| 700 | 700 | — |
| 701 | 701 | — |
| 702 | 702 | — |
| 703 | 703 | — |
| 704 | 704 | — |
| 705 | 705 | — |
| 706 | 706 | — |
| 707 | 707 | — |
| 708 | 708 | — |
| 709 | 709 | — |
| 710 | 710 | — |
| 711 | 711 | — |
| 712 | 712 | — |
| 713 | 713 | — |
| 714 | 714 | — |
| 715 | 715 | — |
| 716 | 716 | — |
| 717 | 717 | — |
| 718 | 718 | — |
| 719 | 719 | — |
| 720 | 720 | — |
| 721 | 721 | — |
| 722 | 722 | — |
| 723 | 723 | — |
| 724 | 724 | — |
| 725 | 725 | — |
| 726 | 726 | — |
| 727 | 727 | — |
| 728 | 728 | — |
| 729 | 729 | — |
| 730 | 730 | — |
| 731 | 731 | — |
| 732 | 732 | — |
| 733 | 733 | — |
| 734 | 734 | — |
| 735 | 735 | — |
| 736 | 736 | — |
| 737 | 737 | — |
| 738 | 738 | — |
| 739 | 739 | — |
| 740 | 740 | — |
| 741 | 741 | — |
| 742 | 742 | — |
| 743 | 743 | — |
| 744 | 744 | — |
| 745 | 745 | — |
| 746 | 746 | — |
| 747 | 747 | — |
| 748 | 748 | — |
| 749 | 749 | — |
| 750 | 750 | — |
| 751 | 751 | — |
| 752 | 752 | — |
| 753 | 753 | — |
| 754 | 754 | — |
| 755 | 755 | — |
| 756 | 756 | — |
| 757 | 757 | — |
| 758 | 758 | — |
| 759 | 759 | — |
| 760 | 760 | — |
| 761 | 761 | — |
| 762 | 762 | — |
| 763 | 763 | — |
| 764 | 764 | — |
| 765 | 765 | — |
| 766 | 766 | — |
| 767 | 767 | — |
| 768 | 768 | — |
| 769 | 769 | — |
| 770 | 770 | — |
| 771 | 771 | — |
| 772 | 772 | — |
| 773 | 773 | — |
| 774 | 774 | — |
| 775 | 775 | — |
| 776 | 776 | — |
| 777 | 777 | — |
| 778 | 778 | — |
| 779 | 779 | — |
| 780 | 780 | — |
| 781 | 781 | — |
| 782 | 782 | — |
| 783 | 783 | — |
| 784 | 784 | — |
| 785 | 785 | — |
| 786 | 786 | — |
| 787 | 787 | — |
| 788 | 788 | — |
| 789 | 789 | — |
| 790 | 790 | — |
| 791 | 791 | — |
| 792 | 792 | — |
| 793 | 793 | — |
| 794 | 794 | — |
| 795 | 795 | — |
| 796 | 796 | — |
| 797 | 797 | — |
| 798 | 798 | — |
| 799 | 799 | — |
| 800 | 800 | — |
| 801 | 801 | — |
| 802 | 802 | — |
| 803 | 803 | — |
| 804 | 804 | — |
| 805 | 805 | — |
| 806 | 806 | — |
| 807 | 807 | — |
| 808 | 808 | — |
| 809 | 809 | — |
| 810 | 810 | — |
| 811 | 811 | — |
| 812 | 812 | — |
| 813 | 813 | — |
| 814 | 814 | — |
| 815 | 815 | — |
| 816 | 816 | — |
| 817 | 817 | — |
| 818 | 818 | — |
| 819 | 819 | — |
| 820 | 820 | — |
| 821 | 821 | — |
| 822 | 822 | — |
| 823 | 823 | — |
| 824 | 824 | — |
| 825 | 825 | — |
| 826 | 826 | — |
| 827 | 827 | — |
| 828 | 828 | — |
| 829 | 829 | — |
| 830 | 830 | — |
| 831 | 831 | — |
| 832 | 832 | — |
| 833 | 833 | — |
| 834 | 834 | — |
| 835 | 835 | — |
| 836 | 836 | — |
| 837 | 837 | — |
| 838 | 838 | — |
| 839 | 839 | — |
| 840 | 840 | — |
| 841 | 841 | — |
| 842 | 842 | — |
| 843 | 843 | — |
| 844 | 844 | — |
| 845 | 845 | — |
| 846 | 846 | — |
| 847 | 847 | — |
| 848 | 848 | — |
| 849 | 849 | — |
| 850 | 850 | — |
| 851 | 851 | — |
| 852 | 852 | — |
| 853 | 853 | — |
| 854 | 854 | — |
| 855 | 855 | — |
| 856 | 856 | — |
| 857 | 857 | — |
| 858 | 858 | — |
| 859 | 859 | — |
| 860 | 860 | — |
| 861 | 861 | — |
| 862 | 862 | — |
| 863 | 863 | — |
| 864 | 864 | — |
| 865 | 865 | — |
| 866 | 866 | — |
| 867 | 867 | — |
| 868 | 868 | — |
| 869 | 869 | — |
| 870 | 870 | — |
| 871 | 871 | — |
| 872 | 872 | — |
| 873 | 873 | — |
| 874 | 874 | — |
| 875 | 875 | — |
| 876 | 876 | — |
| 877 | 877 | — |
| 878 | 878 | — |
| 879 | 879 | — |
| 880 | 880 | — |
| 881 | 881 | — |
| 882 | 882 | — |
| 883 | 883 | — |
| 884 | 884 | — |
| 885 | 885 | — |
| 886 | 886 | — |
| 887 | 887 | — |
| 888 | 888 | — |
| 889 | 889 | — |
| 890 | 890 | — |
| 891 | 891 | — |
| 892 | 892 | — |
| 893 | 893 | — |
| 894 | 894 | — |
| 895 | 895 | — |
| 896 | 896 | — |
| 897 | 897 | — |
| 898 | 898 | — |
| 899 | 899 | — |
| 900 | 900 | — |
| 901 | 901 | — |
| 902 | 902 | — |
| 903 | 903 | — |
| 904 | 904 | — |
| 905 | 905 | — |
| 906 | 906 | — |
| 907 | 907 | — |
| 908 | 908 | — |
| 909 | 909 | — |
| 910 | 910 | — |
| 911 | 911 | — |
| 912 | 912 | — |
| 913 | 913 | — |
| 914 | 914 | — |
| 915 | 915 | — |
| 916 | 916 | — |
| 917 | 917 | — |
| 918 | 918 | — |
| 919 | 919 | — |
| 920 | 920 | — |
| 921 | 921 | — |
| 922 | 922 | — |
| 923 | 923 | — |
| 924 | 924 | — |
| 925 | 925 | — |
| 926 | 926 | — |
| 927 | 927 | — |
| 928 | 928 | — |
| 929 | 929 | — |
| 930 | 930 | — |
| 931 | 931 | — |
| 932 | 932 | — |
| 933 | 933 | — |
| 934 | 934 | — |
| 935 | 935 | — |
| 936 | 936 | — |
| 937 | 937 | — |
| 938 | 938 | — |
| 939 | 939 | — |
| 940 | 940 | — |
| 941 | 941 | — |
| 942 | 942 | — |
| 943 | 943 | — |
| 944 | 944 | — |
| 945 | 945 | — |
| 946 | 946 | — |
| 947 | 947 | — |
| 948 | 948 | — |
| 949 | 949 | — |
| 950 | 950 | — |
| 951 | 951 | — |
| 952 | 952 | — |
| 953 | 953 | — |
| 954 | 954 | — |
| 955 | 955 | — |
| 956 | 956 | — |
| 957 | 957 | — |
| 958 | 958 | — |
| 959 | 959 | — |
| 960 | 960 | — |
| 961 | 961 | — |
| 962 | 962 | — |
| 963 | 963 | — |
| 964 | 964 | — |
| 965 | 965 | — |
| 966 | 966 | — |
| 967 | 967 | — |
| 968 | 968 | — |
| 969 | 969 | — |
| 970 | 970 | — |
| 971 | 971 | — |
| 972 | 972 | — |
| 973 | 973 | — |
| 974 | 974 | — |
| 975 | 975 | — |
| 976 | 976 | — |
| 977 | 977 | — |
| 978 | 978 | — |
| 979 | 979 | — |
| 980 | 980 | — |
| 981 | 981 | — |
| 982 | 982 | — |
| 983 | 983 | — |
| 984 | 984 | — |
| 985 | 985 | — |
| 986 | 986 | — |
| 987 | 987 | — |
| 988 | 988 | — |
| 989 | 989 | — |
| 990 | 990 | — |
| 991 | 991 | — |
| 992 | 992 | — |
| 993 | 993 | — |
| 994 | 994 | — |
| 995 | 995 | — |
| 996 | 996 | — |
| 997 | 997 | — |
| 998 | 998 | — |
| 999 | 999 | — |
| 1000 | 1000 | — |
| 1001 | 1001 | — |
| 1002 | 1002 | — |
| 1003 | 1003 | — |
| 1004 | 1004 | — |
| 1005 | 1005 | — |
| 1006 | 1006 | — |
| 1007 | 1007 | — |
| 1008 | 1008 | — |
| 1009 | 1009 | — |
| 1010 | 1010 | — |
| 1011 | 1011 | — |
| 1012 | 1012 | — |
| 1013 | 1013 | — |
| 1014 | 1014 | — |
| 1015 | 1015 | — |
| 1016 | 1016 | — |
| 1017 | 1017 | — |
| 1018 | 1018 | — |
| 1019 | 1019 | — |
| 1020 | 1020 | — |
| 1021 | 1021 | — |
| 1022 | 1022 | — |
| 1023 | 1023 | — |
| 1024 | 1024 | — |
| 1025 | 1025 | — |
| 1026 | 1026 | — |
| 1027 | 1027 | — |
| 1028 | 1028 | — |
| 1029 | 1029 | — |
| 1030 | 1030 | — |
| 1031 | 1031 | — |
| 1032 | 1032 | — |
| 1033 | 1033 | — |
| 1034 | 1034 | — |
| 1035 | 1035 | — |
| 1036 | 1036 | — |
| 1037 | 1037 | — |
| 1038 | 1038 | — |
| 1039 | 1039 | — |
| 1040 | 1040 | — |
| 1041 | 1041 | — |
| 1042 | 1042 | — |
| 1043 | 1043 | — |
| 1044 | 1044 | — |
| 1045 | 1045 | — |
| 1046 | 1046 | — |
| 1047 | 1047 | — |
| 1048 | 1048 | — |
| 1049 | 1049 | — |
| 1050 | 1050 | — |
| 1051 | 1051 | — |
| 1052 | 1052 | — |
| 1053 | 1053 | — |
| 1054 | 1054 | — |
| 1055 | 1055 | — |
| 1056 | 1056 | — |
| 1057 | 1057 | — |
| 1058 | 1058 | — |
| 1059 | 1059 | — |
| 1060 | 1060 | — |
| 1061 | 1061 | — |
| 1062 | 1062 | — |
| 1063 | 1063 | — |
| 1064 | 1064 | — |
| 1065 | 1065 | — |
| 1066 | 1066 | — |
| 1067 | 1067 | — |
| 1068 | 1068 | — |
| 1069 | 1069 | — |
| 1070 | 1070 | — |
| 1071 | 1071 | — |
| 1072 | 1072 | — |
| 1073 | 1073 | — |
| 1074 | 1074 | — |
| 1075 | 1075 | — |
| 1076 | 1076 | — |
| 1077 | 1077 | — |
| 1078 | 1078 | — |
| 1079 | 1079 | — |
| 1080 | 1080 | — |
| 1081 | 1081 | — |
| 1082 | 1082 | — |
| 1083 | 1083 | — |
| 1084 | 1084 | — |
| 1085 | 1085 | — |
| 1086 | 1086 | — |
| 1087 | 1087 | — |
| 1088 | 1088 | — |
| 1089 | 1089 | — |
| 1090 | 1090 | — |
| 1091 | 1091 | — |
| 1092 | 1092 | — |
| 1093 | 1093 | — |
| 1094 | 1094 | — |
| 1095 | 1095 | — |
| 1096 | 1096 | — |
| 1097 | 1097 | — |
| 1098 | 1098 | — |
| 1099 | 1099 | — |
| 1100 | 1100 | — |
| 1101 | 1101 | — |
| 1102 | 1102 | — |
| 1103 | 1103 | — |
| 1104 | 1104 | — |
| 1105 | 1105 | — |
| 1106 | 1106 | — |
| 1107 | 1107 | — |
| 1108 | 1108 | — |
| 1109 | 1109 | — |
| 1110 | 1110 | — |
| 1111 | 1111 | — |
| 1112 | 1112 | — |
| 1113 | 1113 | — |
| 1114 | 1114 | — |
| 1115 | 1115 | — |
| 1116 | 1116 | — |
| 1117 | 1117 | — |
| 1118 | 1118 | — |
| 1119 | 1119 | — |
| 1120 | 1120 | — |
| 1121 | 1121 | — |
| 1122 | 1122 | — |
| 1123 | 1123 | — |
| 1124 | 1124 | — |
| 1125 | 1125 | — |
| 1126 | 1126 | — |
| 1127 | 1127 | — |
| 1128 | 1128 | — |
| 1129 | 1129 | — |
| 1130 | 1130 | — |
| 1131 | 1131 | — |
| 1132 | 1132 | — |
| 1133 | 1133 | — |
| 1134 | 1134 | — |
| 1135 | 1135 | — |
| 1136 | 1136 | — |
| 1137 | 1137 | — |
| 1138 | 1138 | — |
| 1139 | 1139 | — |
| 1140 | 1140 | — |
| 1141 | 1141 | — |
| 1142 | 1142 | — |
| 1143 | 1143 | — |
| 1144 | 1144 | — |
| 1145 | 1145 | — |
| 1146 | 1146 | — |
| 1147 | 1147 | — |
| 1148 | 1148 | — |
| 1149 | 1149 | — |
| 1150 | 1150 | — |
| 1151 | 1151 | — |
| 1152 | 1152 | — |
| 1153 | 1153 | — |
| 1154 | 1154 | — |
| 1155 | 1155 | — |
| 1156 | 1156 | — |
| 1157 | 1157 | — |
| 1158 | 1158 | — |
| 1159 | 1159 | — |
| 1160 | 1160 | — |
| 1161 | 1161 | — |
| 1162 | 1162 | — |
| 1163 | 1163 | — |
| 1164 | 1164 | — |
| 1165 | 1165 | — |
| 1166 | 1166 | — |
| 1167 | 1167 | — |
| 1168 | 1168 | — |
| 1169 | 1169 | — |
| 1170 | 1170 | — |
| 1171 | 1171 | — |
| 1172 | 1172 | — |
| 1173 | 1173 | — |
| 1174 | 1174 | — |
| 1175 | 1175 | — |
| 1176 | 1176 | — |
| 1177 | 1177 | — |
| 1178 | 1178 | — |
| 1179 | 1179 | — |
| 1180 | 1180 | — |
| 1181 | 1181 | — |
| 1182 | 1182 | — |
| 1183 | 1183 | — |
| 1184 | 1184 | — |
| 1185 | 1185 | — |
| 1186 | 1186 | — |
| 1187 | 1187 | — |
| 1188 | 1188 | — |
| 1189 | 1189 | — |
| 1190 | 1190 | — |
| 1191 | 1191 | — |
| 1192 | 1192 | — |
| 1193 | 1193 | — |
| 1194 | 1194 | — |
| 1195 | 1195 | — |
| 1196 | 1196 | — |
| 1197 | 1197 | — |
| 1198 | 1198 | — |
| 1199 | 1199 | — |
| 1200 | 1200 | — |
| 1201 | 1201 | — |
| 1202 | 1202 | — |
| 1203 | 1203 | — |
| 1204 | 1204 | — |
| 1205 | 1205 | — |
| 1206 | 1206 | — |
| 1207 | 1207 | — |
| 1208 | 1208 | — |
| 1209 | 1209 | — |
| 1210 | 1210 | — |
| 1211 | 1211 | — |
| 1212 | 1212 | — |
| 1213 | 1213 | — |
| 1214 | 1214 | — |
| 1215 | 1215 | — |
| 1216 | 1216 | — |
| 1217 | 1217 | — |
| 1218 | 1218 | — |
| 1219 | 1219 | — |
| 1220 | 1220 | — |
| 1221 | 1221 | — |
| 1222 | 1222 | — |
| 1223 | 1223 | — |
| 1224 | 1224 | — |
| 1225 | 1225 | — |
| 1226 | 1226 | — |
| 1227 | 1227 | — |
| 1228 | 1228 | — |
| 1229 | 1229 | — |
| 1230 | 1230 | — |
| 1231 | 1231 | — |
| 1232 | 1232 | — |
| 1233 | 1233 | — |
| 1234 | 1234 | — |
| 1235 | 1235 | — |
| 1236 | 1236 | — |
| 1237 | 1237 | — |
| 1238 | 1238 | — |
| 1239 | 1239 | — |
| 1240 | 1240 | — |
| 1241 | 1241 | — |
| 1242 | 1242 | — |
| 1243 | 1243 | — |
| 1244 | 1244 | — |
| 1245 | 1245 | — |
| 1246 | 1246 | — |
| 1247 | 1247 | — |
| 1248 | 1248 | — |
| 1249 | 1249 | — |
| 1250 | 1250 | — |
| 1251 | 1251 | — |
| 1252 | 1252 | — |
| 1253 | 1253 | — |
| 1254 | 1254 | — |
| 1255 | 1255 | — |
| 1256 | 1256 | — |
| 1257 | 1257 | — |
| 1258 | 1258 | — |
| 1259 | 1259 | — |
| 1260 | 1260 | — |
| 1261 | 1261 | — |
| 1262 | 1262 | — |
| 1263 | 1263 | — |
| 1264 | 1264 | — |
| 1265 | 1265 | — |
| 1266 | 1266 | — |
| 1267 | 1267 | — |
| 1268 | 1268 | — |
| 1269 | 1269 | — |
| 1270 | 1270 | — |
| 1271 | 1271 | — |
| 1272 | 1272 | — |
| 1273 | 1273 | — |
| 1274 | 1274 | — |
| 1275 | 1275 | — |
| 1276 | 1276 | — |
| 1277 | 1277 | — |
| 1278 | 1278 | — |
| 1279 | 1279 | — |
| 1280 | 1280 | — |
| 1281 | 1281 | — |
| 1282 | 1282 | — |
| 1283 | 1283 | — |
| 1284 | 1284 | — |
| 1285 | 1285 | — |
| 1286 | 1286 | — |
| 1287 | 1287 | — |
| 1288 | 1288 | — |
| 1289 | 1289 | — |
| 1290 | 1290 | — |
| 1291 | 1291 | — |
| 1292 | 1292 | — |
| 1293 | 1293 | — |
| 1294 | 1294 | — |
| 1295 | 1295 | — |
| 1296 | 1296 | — |
| 1297 | 1297 | — |
| 1298 | 1298 | — |
| 1299 | 1299 | — |
| 1300 | 1300 | — |
| 1301 | 1301 | — |
| 1302 | 1302 | — |
| 1303 | 1303 | — |
| 1304 | 1304 | — |
| 1305 | 1305 | — |
| 1306 | 1306 | — |
| 1307 | 1307 | — |
| 1308 | 1308 | — |
| 1309 | 1309 | — |
| 1310 | 1310 | — |
| 1311 | 1311 | — |
| 1312 | 1312 | — |
| 1313 | 1313 | — |
| 1314 | 1314 | — |
| 1315 | 1315 | — |
| 1316 | 1316 | — |
| 1317 | 1317 | — |
| 1318 | 1318 | — |
| 1319 | 1319 | — |
| 1320 | 1320 | — |
| 1321 | 1321 | — |
| 1322 | 1322 | — |
| 1323 | 1323 | — |
| 1324 | 1324 | — |
| 1325 | 1325 | — |
| 1326 | 1326 | — |
| 1327 | 1327 | — |
| 1328 | 1328 | — |
| 1329 | 1329 | — |
| 1330 | 1330 | — |
| 1331 | 1331 | — |
| 1332 | 1332 | — |
| 1333 | 1333 | — |
| 1334 | 1334 | — |
| 1335 | 1335 | — |
| 1336 | 1336 | — |
| 1337 | 1337 | — |
| 1338 | 1338 | — |
| 1339 | 1339 | — |
| 1340 | 1340 | — |
| 1341 | 1341 | — |
| 1342 | 1342 | — |
| 1343 | 1343 | — |
| 1344 | 1344 | — |
| 1345 | 1345 | — |
| 1346 | 1346 | — |
| 1347 | 1347 | — |
| 1348 | 1348 | — |
| 1349 | 1349 | — |
| 1350 | 1350 | — |
| 1351 | 1351 | — |
| 1352 | 1352 | — |
| 1353 | 1353 | — |
| 1354 | 1354 | — |
| 1355 | 1355 | — |
| 1356 | 1356 | — |
| 1357 | 1357 | — |
| 1358 | 1358 | — |
| 1359 | 1359 | — |
| 1360 | 1360 | — |
| 1361 | 1361 | — |
| 1362 | 1362 | — |
| 1363 | 1363 | — |
| 1364 | 1364 | — |
| 1365 | 1365 | — |
| 1366 | 1366 | — |
| 1367 | 1367 | — |
| 1368 | 1368 | — |
| 1369 | 1369 | — |
| 1370 | 1370 | — |
| 1371 | 1371 | — |
| 1372 | 1372 | — |
| 1373 | 1373 | — |
| 1374 | 1374 | — |
| 1375 | 1375 | — |
| 1376 | 1376 | — |
| 1377 | 1377 | — |
| 1378 | 1378 | — |
| 1379 | 1379 | — |
| 1380 | 1380 | — |
| 1381 | 1381 | — |
| 1382 | 1382 | — |
| 1383 | 1383 | — |
| 1384 | 1384 | — |
| 1385 | 1385 | — |
| 1386 | 1386 | — |
| 1387 | 1387 | — |
| 1388 | 1388 | — |
| 1389 | 1389 | — |
| 1390 | 1390 | — |
| 1391 | 1391 | — |
| 1392 | 1392 | — |
| 1393 | 1393 | — |
| 1394 | 1394 | — |
| 1395 | 1395 | — |
| 1396 | 1396 | — |
| 1397 | 1397 | — |
| 1398 | 1398 | — |
| 1399 | 1399 | — |
| 1400 | 1400 | — |
| 1401 | 1401 | — |
| 1402 | 1402 | — |
| 1403 | 1403 | — |
| 1404 | 1404 | — |
| 1405 | 1405 | — |
| 1406 | 1406 | — |
| 1407 | 1407 | — |
| 1408 | 1408 | — |
| 1409 | 1409 | — |
| 1410 | 1410 | — |
| 1411 | 1411 | — |
| 1412 | 1412 | — |
| 1413 | 1413 | — |
| 1414 | 1414 | — |
| 1415 | 1415 | — |
| 1416 | 1416 | — |
| 1417 | 1417 | — |
| 1418 | 1418 | — |
| 1419 | 1419 | — |
| 1420 | 1420 | — |
| 1421 | 1421 | — |
| 1422 | 1422 | — |
| 1423 | 1423 | — |
| 1424 | 1424 | — |
| 1425 | 1425 | — |
| 1426 | 1426 | — |
| 1427 | 1427 | — |
| 1428 | 1428 | — |
| 1429 | 1429 | — |
| 1430 | 1430 | — |
| 1431 | 1431 | — |
| 1432 | 1432 | — |
| 1433 | 1433 | — |
| 1434 | 1434 | — |
| 1435 | 1435 | — |
| 1436 | 1436 | — |
| 1437 | 1437 | — |
| 1438 | 1438 | — |
| 1439 | 1439 | — |
| 1440 | 1440 | — |
| 1441 | 1441 | — |
| 1442 | 1442 | — |
| 1443 | 1443 | — |
| 1444 | 1444 | — |
| 1445 | 1445 | — |
| 1446 | 1446 | — |
| 1447 | 1447 | — |
| 1448 | 1448 | — |
| 1449 | 1449 | — |
| 1450 | 1450 | — |
| 1451 | 1451 | — |
| 1452 | 1452 | — |
| 1453 | 1453 | — |
| 1454 | 1454 | — |
| 1455 | 1455 | — |
| 1456 | 1456 | — |
| 1457 | 1457 | — |
| 1458 | 1458 | — |
| 1459 | 1459 | — |
| 1460 | 1460 | — |
| 1461 | 1461 | — |
| 1462 | 1462 | — |
| 1463 | 1463 | — |
| 1464 | 1464 | — |
| 1465 | 1465 | — |
| 1466 | 1466 | — |
| 1467 | 1467 | — |
| 1468 | 1468 | — |
| 1469 | 1469 | — |
| 1470 | 1470 | — |
| 1471 | 1471 | — |
| 1472 | 1472 | — |
| 1473 | 1473 | — |
| 1474 | 1474 | — |
| 1475 | 1475 | — |
| 1476 | 1476 | — |
| 1477 | 1477 | — |
| 1478 | 1478 | — |
| 1479 | 1479 | — |
| 1480 | 1480 | — |
| 1481 | 1481 | — |
| 1482 | 1482 | — |
| 1483 | 1483 | — |
| 1484 | 1484 | — |
| 1485 | 1485 | — |
| 1486 | 1486 | — |
| 1487 | 1487 | — |
| 1488 | 1488 | — |
| 1489 | 1489 | — |
| 1490 | 1490 | — |
| 1491 | 1491 | — |
| 1492 | 1492 | — |
| 1493 | 1493 | — |
| 1494 | 1494 | — |
| 1495 | 1495 | — |
| 1496 | 1496 | — |
| 1497 | 1497 | — |
| 1498 | 1498 | — |
| 1499 | 1499 | — |
| 1500 | 1500 | — |
| 1501 | 1501 | — |
| 1502 | 1502 | — |
| 1503 | 1503 | — |
| 1504 | 1504 | — |
| 1505 | 1505 | — |
| 1506 | 1506 | — |
| 1507 | 1507 | — |
| 1508 | 1508 | — |
| 1509 | 1509 | — |
| 1510 | 1510 | — |
| 1511 | 1511 | — |
| 1512 | 1512 | — |
| 1513 | 1513 | — |
| 1514 | 1514 | — |
| 1515 | 1515 | — |
| 1516 | 1516 | — |
| 1517 | 1517 | — |
| 1518 | 1518 | — |
| 1519 | 1519 | — |
| 1520 | 1520 | — |
| 1521 | 1521 | — |
| 1522 | 1522 | — |
| 1523 | 1523 | — |
| 1524 | 1524 | — |
| 1525 | 1525 | — |
| 1526 | 1526 | — |
| 1527 | 1527 | — |
| 1528 | 1528 | — |
| 1529 | 1529 | — |
| 1530 | 1530 | — |
| 1531 | 1531 | — |
| 1532 | 1532 | — |
| 1533 | 1533 | — |
| 1534 | 1534 | — |
| 1535 | 1535 | — |
| 1536 | 1536 | — |
| 1537 | 1537 | — |
| 1538 | 1538 | — |
| 1539 | 1539 | — |
| 1540 | 1540 | — |
| 1541 | 1541 | — |
| 1542 | 1542 | — |
| 1543 | 1543 | — |
| 1544 | 1544 | — |
| 1545 | 1545 | — |
| 1546 | 1546 | — |
| 1547 | 1547 | — |
| 1548 | 1548 | — |
| 1549 | 1549 | — |
| 1550 | 1550 | — |
| 1551 | 1551 | — |
| 1552 | 1552 | — |
| 1553 | 1553 | — |
| 1554 | 1554 | — |
| 1555 | 1555 | — |
| 1556 | 1556 | — |
| 1557 | 1557 | — |
| 1558 | 1558 | — |
| 1559 | 1559 | — |
| 1560 | 1560 | — |
| 1561 | 1561 | — |
| 1562 | 1562 | — |
| 1563 | 1563 | — |
| 1564 | 1564 | — |
| 1565 | 1565 | — |
| 1566 | 1566 | — |
| 1567 | 1567 | — |
| 1568 | 1568 | — |
| 1569 | 1569 | — |
| 1570 | 1570 | — |
| 1571 | 1571 | — |
| 1572 | 1572 | — |
| 1573 | 1573 | — |
| 1574 | 1574 | — |
| 1575 | 1575 | — |
| 1576 | 1576 | — |
| 1577 | 1577 | — |
| 1578 | 1578 | — |
| 1579 | 1579 | — |
| 1580 | 1580 | — |
| 1581 | 1581 | — |
| 1582 | 1582 | — |
| 1583 | 1583 | — |
| 1584 | 1584 | — |
| 1585 | 1585 | — |
| 1586 | 1586 | — |
| 1587 | 1587 | — |
| 1588 | 1588 | — |
| 1589 | 1589 | — |
| 1590 | 1590 | — |
| 1591 | 1591 | — |
| 1592 | 1592 | — |
| 1593 | 1593 | — |
| 1594 | 1594 | — |
| 1595 | 1595 | — |
| 1596 | 1596 | — |
| 1597 | 1597 | — |
| 1598 | 1598 | — |
| 1599 | 1599 | — |
| 1600 | 1600 | — |
| 1601 | 1601 | — |
| 1602 | 1602 | — |
| 1603 | 1603 | — |
| 1604 | 1604 | — |
| 1605 | 1605 | — |
| 1606 | 1606 | — |
| 1607 | 1607 | — |
| 1608 | 1608 | — |
| 1609 | 1609 | — |
| 1610 | 1610 | — |
| 1611 | 1611 | — |
| 1612 | 1612 | — |
| 1613 | 1613 | — |
| 1614 | 1614 | — |
| 1615 | 1615 | — |
| 1616 | 1616 | — |
| 1617 | 1617 | — |
| 1618 | 1618 | — |
| 1619 | 1619 | — |
| 1620 | 1620 | — |
| 1621 | 1621 | — |
| 1622 | 1622 | — |
| 1623 | 1623 | — |
| 1624 | 1624 | — |
| 1625 | 1625 | — |
| 1626 | 1626 | — |
| 1627 | 1627 | — |
| 1628 | 1628 | — |
| 1629 | 1629 | — |
| 1630 | 1630 | — |
| 1631 | 1631 | — |
| 1632 | 1632 | — |
| 1633 | 1633 | — |
| 1634 | 1634 | — |
| 1635 | 1635 | — |
| 1636 | 1636 | — |
| 1637 | 1637 | — |
| 1638 | 1638 | — |
| 1639 | 1639 | — |
| 1640 | 1640 | — |
| 1641 | 1641 | — |
| 1642 | 1642 | — |
| 1643 | 1643 | — |
| 1644 | 1644 | — |
| 1645 | 1645 | — |
| 1646 | 1646 | — |
| 1647 | 1647 | — |
| 1648 | 1648 | — |
| 1649 | 1649 | — |
| 1650 | 1650 | — |
| 1651 | 1651 | — |
| 1652 | 1652 | — |
| 1653 | 1653 | — |
| 1654 | 1654 | — |
| 1655 | 1655 | — |
| 1656 | 1656 | — |
| 1657 | 1657 | — |
| 1658 | 1658 | — |
| 1659 | 1659 | — |
| 1660 | 1660 | — |
| 1661 | 1661 | — |
| 1662 | 1662 | — |
| 1663 | 1663 | — |
| 1664 | 1664 | — |
| 1665 | 1665 | — |
| 1666 | 1666 | — |
| 1667 | 1667 | — |
| 1668 | 1668 | — |
| 1669 | 1669 | — |
| 1670 | 1670 | — |
| 1671 | 1671 | — |
| 1672 | 1672 | — |
| 1673 | 1673 | — |
| 1674 | 1674 | — |
| 1675 | 1675 | — |
| 1676 | 1676 | — |
| 1677 | 1677 | — |
| 1678 | 1678 | — |
| 1679 | 1679 | — |
| 1680 | 1680 | — |
| 1681 | 1681 | — |
| 1682 | 1682 | — |
| 1683 | 1683 | — |
| 1684 | 1684 | — |
| 1685 | 1685 | — |
| 1686 | 1686 | — |
| 1687 | 1687 | — |
| 1688 | 1688 | — |
| 1689 | 1689 | — |
| 1690 | 1690 | — |
| 1691 | 1691 | — |
| 1692 | 1692 | — |
| 1693 | 1693 | — |
| 1694 | 1694 | — |
| 1695 | 1695 | — |
| 1696 | 1696 | — |
| 1697 | 1697 | — |
| 1698 | 1698 | — |
| 1699 | 1699 | — |
| 1700 | 1700 | — |
| 1701 | 1701 | — |
| 1702 | 1702 | — |
| 1703 | 1703 | — |
| 1704 | 1704 | — |
| 1705 | 1705 | — |
| 1706 | 1706 | — |
| 1707 | 1707 | — |
| 1708 | 1708 | — |
| 1709 | 1709 | — |
| 1710 | 1710 | — |
| 1711 | 1711 | — |
| 1712 | 1712 | — |
| 1713 | 1713 | — |
| 1714 | 1714 | — |
| 1715 | 1715 | — |
| 1716 | 1716 | — |
| 1717 | 1717 | — |
| 1718 | 1718 | — |
| 1719 | 1719 | — |
| 1720 | 1720 | — |
| 1721 | 1721 | — |
| 1722 | 1722 | — |
| 1723 | 1723 | — |
| 1724 | 1724 | — |
| 1725 | 1725 | — |
| 1726 | 1726 | — |
| 1727 | 1727 | — |
| 1728 | 1728 | — |
| 1729 | 1729 | — |
| 1730 | 1730 | — |
| 1731 | 1731 | — |
| 1732 | 1732 | — |
| 1733 | 1733 | — |
| 1734 | 1734 | — |
| 1735 | 1735 | — |
| 1736 | 1736 | — |
| 1737 | 1737 | — |
| 1738 | 1738 | — |
| 1739 | 1739 | — |
| 1740 | 1740 | — |
| 1741 | 1741 | — |
| 1742 | 1742 | — |
| 1743 | 1743 | — |
| 1744 | 1744 | — |
| 1745 | 1745 | — |
| 1746 | 1746 | — |
| 1747 | 1747 | — |
| 1748 | 1748 | — |
| 1749 | 1749 | — |
| 1750 | 1750 | — |
| 1751 | 1751 | — |
| 1752 | 1752 | — |
| 1753 | 1753 | — |
| 1754 | 1754 | — |
| 1755 | 1755 | — |
| 1756 | 1756 | — |
| 1757 | 1757 | — |
| 1758 | 1758 | — |
| 1759 | 1759 | — |
| 1760 | 1760 | — |
| 1761 | 1761 | — |
| 1762 | 1762 | — |
| 1763 | 1763 | — |
| 1764 | 1764 | — |
| 1765 | 1765 | — |
| 1766 | 1766 | — |
| 1767 | 1767 | — |
| 1768 | 1768 | — |
| 1769 | 1769 | — |
| 1770 | 1770 | — |
| 1771 | 1771 | — |
| 1772 | 1772 | — |
| 1773 | 1773 | — |
| 1774 | 1774 | — |
| 1775 | 1775 | — |
| 1776 | 1776 | — |
| 1777 | 1777 | — |
| 1778 | 1778 | — |
| 1779 | 1779 | — |
| 1780 | 1780 | — |
| 1781 | 1781 | — |
| 1782 | 1782 | — |
| 1783 | 1783 | — |
| 1784 | 1784 | — |
| 1785 | 1785 | — |
| 1786 | 1786 | — |
| 1787 | 1787 | — |
| 1788 | 1788 | — |
| 1789 | 1789 | — |
| 1790 | 1790 | — |
| 1791 | 1791 | — |
| 1792 | 1792 | — |
| 1793 | 1793 | — |
| 1794 | 1794 | — |
| 1795 | 1795 | — |
| 1796 | 1796 | — |
| 1797 | 1797 | — |
| 1798 | 1798 | — |
| 1799 | 1799 | — |
| 1800 | 1800 | — |
| 1801 | 1801 | — |
| 1802 | 1802 | — |
| 1803 | 1803 | — |
| 1804 | 1804 | — |
| 1805 | 1805 | — |
| 1806 | 1806 | — |
| 1807 | 1807 | — |
| 1808 | 1808 | — |
| 1809 | 1809 | — |
| 1810 | 1810 | — |
| 1811 | 1811 | — |
| 1812 | 1812 | — |
| 1813 | 1813 | — |
| 1814 | 1814 | — |
| 1815 | 1815 | — |
| 1816 | 1816 | — |
| 1817 | 1817 | — |
| 1818 | 1818 | — |
| 1819 | 1819 | — |
| 1820 | 1820 | — |
| 1821 | 1821 | — |
| 1822 | 1822 | — |
| 1823 | 1823 | — |
| 1824 | 1824 | — |
| 1825 | 1825 | — |
| 1826 | 1826 | — |
| 1827 | 1827 | — |
| 1828 | 1828 | — |
| 1829 | 1829 | — |
| 1830 | 1830 | — |
| 1831 | 1831 | — |
| 1832 | 1832 | — |
| 1833 | 1833 | — |
| 1834 | 1834 | — |
| 1835 | 1835 | — |
| 1836 | 1836 | — |
| 1837 | 1837 | — |
| 1838 | 1838 | — |
| 1839 | 1839 | — |
| 1840 | 1840 | — |
| 1841 | 1841 | — |
| 1842 | 1842 | — |
| 1843 | 1843 | — |
| 1844 | 1844 | — |
| 1845 | 1845 | — |
| 1846 | 1846 | — |
| 1847 | 1847 | — |
| 1848 | 1848 | — |
| 1849 | 1849 | — |
| 1850 | 1850 | — |
| 1851 | 1851 | — |
| 1852 | 1852 | — |
| 1853 | 1853 | — |
| 1854 | 1854 | — |
| 1855 | 1855 | — |
| 1856 | 1856 | — |
| 1857 | 1857 | — |
| 1858 | 1858 | — |
| 1859 | 1859 | — |
| 1860 | 1860 | — |
| 1861 | 1861 | — |
| 1862 | 1862 | — |
| 1863 | 1863 | — |
| 1864 | 1864 | — |
| 1865 | 1865 | — |
| 1866 | 1866 | — |
| 1867 | 1867 | — |
| 1868 | 1868 | — |
| 1869 | 1869 | — |
| 1870 | 1870 | — |
| 1871 | 1871 | — |
| 1872 | 1872 | — |
| 1873 | 1873 | — |
| 1874 | 1874 | — |
| 1875 | 1875 | — |
| 1876 | 1876 | — |
| 1877 | 1877 | — |
| 1878 | 1878 | — |
| 1879 | 1879 | — |
| 1880 | 1880 | — |
| 1881 | 1881 | — |
| 1882 | 1882 | — |
| 1883 | 1883 | — |
| 1884 | 1884 | — |
| 1885 | 1885 | — |
| 1886 | 1886 | — |
| 1887 | 1887 | — |
| 1888 | 1888 | — |
| 1889 | 1889 | — |
| 1890 | 1890 | — |
| 1891 | 1891 | — |
| 1892 | 1892 | — |
| 1893 | 1893 | — |
| 1894 | 1894 | — |
| 1895 | 1895 | — |
| 1896 | 1896 | — |
| 1897 | 1897 | — |
| 1898 | 1898 | — |
| 1899 | 1899 | — |
| 1900 | 1900 | — |
| 1901 | 1901 | — |
| 1902 | 1902 | — |
| 1903 | 1903 | — |
| 1904 | 1904 | — |
| 1905 | 1905 | — |
| 1906 | 1906 | — |
| 1907 | 1907 | — |
| 1908 | 1908 | — |
| 1909 | 1909 | — |
| 1910 | 1910 | — |
| 1911 | 1911 | — |
| 1912 | 1912 | — |
| 1913 | 1913 | — |
| 1914 | 1914 | — |
| 1915 | 1915 | — |
| 1916 | 1916 | — |
| 1917 | 1917 | — |
| 1918 | 1918 | — |
| 1919 | 1919 | — |
| 1920 | 1920 | — |
| 1921 | 1921 | — |
| 1922 | 1922 | — |
| 1923 | 1923 | — |
| 1924 | 1924 | — |
| 1925 | 1925 | — |
| 1926 | 1926 | — |
| 1927 | 1927 | — |
| 1928 | 1928 | — |
| 1929 | 1929 | — |
| 1930 | 1930 | — |
| 1931 | 1931 | — |
| 1932 | 1932 | — |
| 1933 | 1933 | — |
| 1934 | 1934 | — |
| 1935 | 1935 | — |
| 1936 | 1936 | — |
| 1937 | 1937 | — |
| 1938 | 1938 | — |
| 1939 | 1939 | — |
| 1940 | 1940 | — |
| 1941 | 1941 | — |
| 1942 | 1942 | — |
| 1943 | 1943 | — |
| 1944 | 1944 | — |
| 1945 | 1945 | — |
| 1946 | 1946 | — |
| 1947 | 1947 | — |
| 1948 | 1948 | — |
| 1949 | 1949 | — |
| 1950 | 1950 | — |
| 1951 | 1951 | — |
| 1952 | 1952 | — |
| 1953 | 1953 | — |
| 1954 | 1954 | — |
| 1955 | 1955 | — |
| 1956 | 1956 | — |
| 1957 | 1957 | — |
| 1958 | 1958 | — |
| 1959 | 1959 | — |
| 1960 | 1960 | — |
| 1961 | 1961 | — |
| 1962 | 1962 | — |
| 1963 | 1963 | — |
| 1964 | 1964 | — |
| 1965 | 1965 | — |
| 1966 | 1966 | — |
| 1967 | 1967 | — |
| 1968 | 1968 | — |
| 1969 | 1969 | — |
| 1970 | 1970 | — |
| 1971 | 1971 | — |
| 1972 | 1972 | — |
| 1973 | 1973 | — |
| 1974 | 1974 | — |
| 1975 | 1975 | — |
| 1976 | 1976 | — |
| 1977 | 1977 | — |
| 1978 | 1978 | — |
| 1979 | 1979 | — |
| 1980 | 1980 | — |
| 1981 | 1981 | — |
| 1982 | 1982 | — |
| 1983 | 1983 | — |
| 1984 | 1984 | — |
| 1985 | 1985 | — |
| 1986 | 1986 | — |
| 1987 | 1987 | — |
| 1988 | 1988 | — |
| 1989 | 1989 | — |
| 1990 | 1990 | — |
| 1991 | 1991 | — |
| 1992 | 1992 | — |
| 1993 | 1993 | — |
| 1994 | 1994 | — |
| 1995 | 1995 | — |
| 1996 | 1996 | — |
| 1997 | 1997 | — |
| 1998 | 1998 | — |
| 1999 | 1999 | — |

#### select: Delivery Against:

| Value | Label | Option id |
| --- | --- | --- |
| — | — | — |
| Purchase Order | Purchase Order | — |
| Roadmap Release | Roadmap Release | — |
| Production Ticket(L3) | Production Ticket(L3) | — |
| Revenue Share(Agreement/Contract) | Revenue Share(Agreement/Contract) | — |

#### radio: Has all the code that is part of the release committed?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 1_no |

#### radio: Has a complete build been performed by the engineering team after all the developers have committed in the sources?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 2_no |

#### radio: Are all the dependencies /API signatures resolved during the build?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 3_no |

#### radio: Are all known integration points of the customer environment/network/context handled as part of the software from the team?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 4_no |

#### radio: Integration Testcase count Successfully executed count Failed Count All Test cases are automated?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 5_no |

#### radio: Are there test cases written specifically for the feature(s) added as part of the release?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 6_no |

#### radio: Are test cases written traceable to a customer requirement?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 7_no |

#### radio: Are all test cases written for the features added & executed?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 8_no |

#### radio: Are all test cases passed?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 9_no |

#### radio: Unit Testcase count Successfully executed count Failed count All Test cases are automated?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 10_no |

#### radio: UAP Testcase count Successully executed Count Failed count All Test cases are automated?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 11_no |

#### radio: Are there test cases written specifically for testing end to end customer scenarios which will be used at the customer place specific to this release?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 12_no |

#### radio: Is there a reference document agreed with the customer for these end to end scenarios?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 13_no |

#### radio: Are all the test cases passed?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 14_no |

#### radio: Have you clearly identified all the regression test cases( Click here for the actual meaning of regression testing) applicable for this release?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 15_no |

#### radio: Are all the identified regression test cases identified executed?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 16_no |

#### radio: Are all the identified regression test cases passed?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 17_no |

#### radio: Is the readme.txt document filled completely as per the template?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 18_no |

#### radio: Is the Software release notes document filled completely as per the template?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 19_no |

#### radio: Are all the known issues (i.e issues which are not defects but are variations from the agreed specifications or features yet to be developed, known or found during internal testing within PU engineering teams or PVG teams or from Implementation teams or GCS teams or customers ) along with work around (if suggested by the Product team) is clearly documented in the Software Release Notes under the appropriate section?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 20_no |

#### radio: Are all the open issues ( i.e issues found during internal testing within PU engineering teams or PVG teams or from Implementation teams or GCS teams or customers and for which there is no fix yet available from your team) documented in the Software Release Notes under the appropriate section? Note: If there are no open issues select YES and you are expected to State NONE under the relevant section in the Software Release note.

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 21_no |

#### radio: Is the rollback procedure clearly documented in the readme.txt? (Applicable only for L3 patch fixes and /or upgrades)

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 22_no |
| NA | NA | — |

#### radio: Is the total activity time (Patch application time + time for Testing of the patch + time to roll back in case of failure) documented in the readme.txt? (Applicable only for L3 patch fixes and /or upgrades)

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 23_no |
| NA | NA | — |

#### radio: Are you confident that this release will fix the problem? (Applicable only for L3 patch fixes and /or upgrades)

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 24_no |
| NA | NA | — |

#### radio: Is the root cause analysis filled for all the L3 issues (Critical, Major & Minor) as per the template here? (Applicable only if this release contain at least one L3 fix) Download RCA Template

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 25_no |
| NA | NA | — |

#### radio: Is the Manager satisfied with overall quality of the Release after personally reviewing all project artifactsc/deliverables?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 26_no |

#### radio: Has Code review Done?

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 27_no |

#### radio: Has Thread ID/MSISDN Captured in the logs Has Application KPI values identified and captured in logs/cdrs

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 28_no |

#### radio: Has design review done which covers: Alarms for Third Party Integration and Application KPIs Table structures, Partitioning Code Reusability Configuration of Features Cross Browser Compatibility for UI components Impact Analysis

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 29_no |

#### radio: Sonar Status(No Technical Debt increase due to new code lines added or modified, For New Module : 'A' as Mandate)

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 30_no |

#### radio: Has load testing Done. Duration of load testing in hours

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 31_no |

#### radio: Is JACOCO/GCOV report available (for Major and Minor Releases.)

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 32_no |

#### radio: If multiple branches are used in delivery, whether the defects fixed are taken care in all the branches and main branch and trunck

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 33_no |

#### radio: Have the changes are taken care in the documentation API, TM

| Value | Label | Option id |
| --- | --- | --- |
| Yes | Yes | — |
| No | No | 34_no |

#### checkbox: I confirm that the above review was done & the findings are traceable.

| Value | Label | Option id |
| --- | --- | --- |
| I confirm that the above review was done & the findings are traceable. | I confirm that the above review was done & the findings are traceable. | — |

### Buttons left unclicked

| Tag | Type | Text | Name | Id |
| --- | --- | --- | --- | --- |
| button | button | event | — | — |
| button | reset | Reset | reset | — |
| input | submit | Submit | submit | — |

## Dependent controls

- #rfr_source (RFR Source:) via script-change: #project_name, #srn.
- #product_unit (Product Unit:) via script-change: #project_name, #srn.
- #project_name (Project Name:) via script-change: #srn.
- #customer (Customer:) via script-change: #location.

## Fields that need manual mapping

- Form 2, select, label "Project Name:", name "project_name", id "project_name"
  - The dropdown has no selectable option yet. Its choices were not in the DOM at inspection time.
  - The dropdown looks dependent and its options were not populated at inspection time.
- Form 2, select, label "Location:", name "location", id "location"
  - The dropdown has no selectable option yet. Its choices were not in the DOM at inspection time.

