app_name = "namariq_saas"
app_title = "Namariq SaaS Control Plane"
app_publisher = "Namariq"
app_description = "Tenant, subscription, and audited provisioning request management for ERPNext hosting"
app_email = ""
app_license = "MIT"

required_apps = ["frappe", "erpnext"]

after_install = "namariq_saas.installer.create_platform_roles"
after_migrate = "namariq_saas.installer.create_platform_roles"
