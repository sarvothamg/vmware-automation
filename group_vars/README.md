# Group Variables

Active vSphere lab variables live in [inventory/group_vars/all.yml](../inventory/group_vars/all.yml) so Ansible loads them relative to `inventory/hosts.yml`.

Credentials are read from local environment variables (`LAB_VCENTER_USER` and `LAB_VCENTER_PASSWORD`) and are never stored in Git. TLS certificate validation (`validate_certs: true`) is enabled by default.
