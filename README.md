# adjutant-ui-org-signup

Horizon signup form extension for `adjutant-ui` that adds configurable
registration fields (defaulting to required `first_name`, `last_name`,
`organization`, and optional `job_title`, `phone`) to the OpenStack signup form.

Designed to work in combination with the
[adjutant-org-signup](https://github.com/adriacloud/adjutant-org-signup)
Adjutant backend plugin.

## Installation

Install into Horizon's Python environment (e.g. via `horizon_pip_packages` in
OpenStack-Ansible):

```bash
pip install adjutant-ui-org-signup
```

## Horizon Configuration

Configure `ADJUTANT_SIGNUP_FORM` in Horizon's `local_settings.py`:

```python
ADJUTANT_SIGNUP_FORM = "adjutant_ui_org_signup.forms.OrgSignupForm"
```

In OpenStack-Ansible (`user_variables.yml`):

```yaml
horizon_pip_packages:
  - adjutant-ui-org-signup

horizon_local_settings_extra:
  ADJUTANT_SIGNUP_FORM: '"adjutant_ui_org_signup.forms.OrgSignupForm"'
```

### Customizing Signup Fields

Optionally define `ADJUTANT_ORG_SIGNUP_EXTRA_FIELDS` in `local_settings.py` to
override the default extra fields. It uses the same field schema as
`RegistrationDetailsAction.fields` in
[adjutant-org-signup](https://github.com/adriacloud/adjutant-org-signup) (plus optional
UI options: `label`, `help_text`, `placeholder`, `autocomplete`, and `attrs`):

```python
ADJUTANT_ORG_SIGNUP_EXTRA_FIELDS = {
    "first_name": {
        "type": "char",
        "label": "First Name",
        "required": True,
        "max_length": 100,
        "autocomplete": "given-name",
    },
    "last_name": {
        "type": "char",
        "label": "Last Name",
        "required": True,
        "max_length": 100,
        "autocomplete": "family-name",
    },
    "organization": {
        "type": "char",
        "label": "Organization",
        "required": True,
        "max_length": 200,
        "autocomplete": "organization",
    },
    "job_title": {
        "type": "char",
        "label": "Job Title",
        "required": False,
        "max_length": 100,
        "autocomplete": "organization-title",
    },
    "phone": {
        "type": "tel",
        "label": "Phone",
        "required": False,
        "max_length": 50,
        "autocomplete": "tel",
    },
}
```

#### Supported Field Types

- `char` (default): text input
- `tel`: text input rendered with `<input type="tel">`
- `email`: email address input
- `boolean`: checkbox
- `integer`: integer input
- `choice`: dropdown (requires a `choices` list)

#### Field Options

- `required` (default: `True`): whether the field is mandatory
- `label`: field label (if omitted, derived from the field name, e.g. `first_name` -> `First Name`)
- `help_text`: helper text shown below the input
- `default`: initial value for the field
- `min_length`, `max_length` (`char` / `tel`): minimum and maximum character length
- `pattern` (`char` / `tel`): regex validated server-side and forwarded to the HTML `pattern` attribute
- `placeholder`, `autocomplete`: HTML input placeholder and browser autofill hint
- `attrs`: dict of extra HTML widget attributes (e.g. `{"title": "Enter a valid phone number"}`)
- `link_url`, `link_text`: adds an external `<a>` link to the label (replaces `{link}` in `label`, or appends after it)

For example, a required GDPR / Privacy Policy consent checkbox:

```python
"privacy_agreed": {
    "type": "boolean",
    "label": "I have read and agree to the {link}",
    "link_text": "Privacy Policy",
    "link_url": "https://example.com/privacy",
    "required": True,
}
```
