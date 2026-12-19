		**********************************************************************
                                 README
		***********************************************************************
	(c) Copyright Comviva Technologies Ltd., All rights reserved.

Product Details
==========================

	Product Name    : mobiquity Pay
	Product Version : Mobiquity_X.9.0.315.7.0
	Date of release : 17-11-2026

README Sections Summary 
==========================
The readme contains the following main sections:
Section 1: Packing List
Section 2: System Requirements
Section 3: Dependencies
Section 4: Installation procedure
Section 5: Downtime and Activity details
Section 6: Housekeeping Configuration
Section 7: Troubleshooting Tips
Section 8: Technical Support Contact Details

1. Packing List/Release contents
================================
The packing list for Mobiquity_X.9.0.315.7.0 includes:

DBscript
version.sql
version_rollback.sql

Backend:

API-Gateway.zip
Auth.zip
DMS.zip
Edge-Proxy.zip
Face-match.zip
Identity-Adapter.zip
Liveness.zip
OCR.zip


Frontend/Apps:
sdk-android.apk
sdk-ios.ipa



2. System Requirements
================================
 
Hardware : 
Refer section 2.2.1 of Filename: InstallationManual_MobiquityPay_vX.9.0.315.7.0.pdf
Dir :: IM
      
Software : 
	1. Database Information : Oracle 19c,Postgres 13.2
	2. OS Information : RHEL 7.6/RHEL 8.6
	3. Apache Tomcat Version : Tomcat 9.0.90
	4. Ansible v2.9
	5. RabbitMQ v3.8.24 Erlang v24.1
	6. Elasticsearch v7.17.23
    7. Java Version: 1.8.0_421	 
		    
3. Dependencies
================================
The following are the listed dependencies for mobiquity Money X.09.00: 
	1. RabbitMQ must be up and running (Present in the Ansible Installer)
	2. Oracle Database server must be up and running
	3. Postgres (Present in the Ansible Installer)
	4. sensu (Present in the Ansible Installer)
	5. Git cloud config (Present in the Ansible Installer)
	6. Elasticsearch (ELK) (Present in the Ansible Installer)
    7. MongoDB should be available
	8. EIG 2.7.4

4. Installation Procedure
================================
For steps on installation, configuration details, and creation of Database Schema details, please refer to the document indicated below.
 
Filename: Installation manual InstallationManual_MobiquityPay_vX.9.0.315.7.0


5. House keeping Configuration
==============================
Not Applicable

6. Troubleshooting Guide
=======================
Refer the Installation manual InstallationManual_MobiquityPay_vX.9.0.315.7.0.pdf

7. Product Architecture with Call flows - High & Low level
============================================================
1)https://docs.comviva.com/display/MOB/Mobiquity+PayX+Logical+Architecture


8. OAM document
================================
NA

9. Down Time Activity Details
=============================
NA

10. Technical Support Contact Details
====================================
For any help please send mail to: 
dibyendu.ghosh@comviva.com

***********************************************************************
