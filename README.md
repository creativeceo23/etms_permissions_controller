### Etms Permissions Controller

This app for frappe Perms controller

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch develop
bench install-app etms_permissions_controller
```

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/etms_permissions_controller
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### CI

This app can use GitHub Actions for CI. The following workflows are configured:

- CI: Installs this app and runs unit tests on every push to `develop` branch.
- Linters: Runs [Frappe Semgrep Rules](https://github.com/frappe/semgrep-rules) and [pip-audit](https://pypi.org/project/pip-audit/) on every pull request.


### License

mit

```
etms_permissions_controller
├─ .editorconfig
├─ .eslintrc
├─ .pre-commit-config.yaml
├─ README.md
├─ etms_permissions_controller
│  ├─ __init__.py
│  ├─ config
│  │  └─ __init__.py
│  ├─ etms_permissions_controller
│  │  ├─ __init__.py
│  │  ├─ doctype
│  │  │  ├─ __init__.py
│  │  │  ├─ new_user_perm_table
│  │  │  │  ├─ __init__.py
│  │  │  │  ├─ new_user_perm_table.json
│  │  │  │  └─ new_user_perm_table.py
│  │  │  └─ user_access_request
│  │  │     ├─ __init__.py
│  │  │     ├─ test_user_access_request.py
│  │  │     ├─ user_access_request.js
│  │  │     ├─ user_access_request.json
│  │  │     └─ user_access_request.py
│  │  └─ features
│  │     └─ create_user.py
│  ├─ hooks.py
│  ├─ modules.txt
│  ├─ patches.txt
│  ├─ public
│  │  ├─ css
│  │  └─ js
│  ├─ templates
│  │  ├─ __init__.py
│  │  ├─ includes
│  │  └─ pages
│  │     └─ __init__.py
│  └─ www
├─ license.txt
└─ pyproject.toml

```