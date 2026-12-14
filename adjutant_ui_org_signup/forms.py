# Copyright 2026, Adria Cloud Services
# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.

from django.conf import settings
from django import forms
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from adjutant_ui.content.signup.forms import SignupForm


DEFAULT_EXTRA_FIELDS = {
    "first_name": {
        "type": "char",
        "label": _("First Name"),
        "required": True,
        "max_length": 100,
        "autocomplete": "given-name",
    },
    "last_name": {
        "type": "char",
        "label": _("Last Name"),
        "required": True,
        "max_length": 100,
        "autocomplete": "family-name",
    },
    "organization": {
        "type": "char",
        "label": _("Organization"),
        "required": True,
        "max_length": 200,
        "autocomplete": "organization",
    },
    "job_title": {
        "type": "char",
        "label": _("Job Title"),
        "required": False,
        "max_length": 100,
        "autocomplete": "organization-title",
    },
    "phone": {
        "type": "tel",
        "label": _("Phone"),
        "required": False,
        "max_length": 50,
        "autocomplete": "tel",
    },
}


def get_configured_extra_fields():
    """Return configured extra signup fields or defaults."""
    configured = getattr(settings, "ADJUTANT_ORG_SIGNUP_EXTRA_FIELDS", None)
    if configured is None:
        return DEFAULT_EXTRA_FIELDS
    return configured


def _normalize_choices(raw_choices, required):
    """Normalize scalar or tuple choices for Django ChoiceField."""
    choices = []
    for item in raw_choices:
        if isinstance(item, (list, tuple)) and len(item) == 2:
            choices.append((item[0], item[1]))
        else:
            choices.append((item, item))
    if not required and not any(value == "" for value, _ in choices):
        choices.insert(0, ("", ""))
    return choices


def _format_label_with_link(label, spec):
    """Attach an escaped external link to a field label when configured."""
    link_url = spec.get("link_url")
    if not link_url:
        return label

    link_text = spec.get("link_text") or link_url
    link = format_html(
        '<a href="{}" target="_blank" rel="noopener noreferrer">{}</a>',
        link_url,
        link_text,
    )
    label_str = str(label)
    if "{link}" in label_str:
        before, after = label_str.split("{link}", 1)
        return format_html("{}{}{}", before, link, after)
    return format_html("{} {}", label, link)


def _build_form_field(name, spec):
    """Build a Django form field from a config specification dict."""
    field_type = spec.get("type", "char")
    required = spec.get("required", True)
    raw_label = spec.get("label") or name.replace("_", " ").title()
    label = _format_label_with_link(raw_label, spec)
    kwargs = {"required": required, "label": label}

    if "help_text" in spec:
        kwargs["help_text"] = spec["help_text"]
    if "default" in spec:
        kwargs["initial"] = spec["default"]

    if field_type in ("char", "tel"):
        if "max_length" in spec:
            kwargs["max_length"] = spec["max_length"]
        if "min_length" in spec:
            kwargs["min_length"] = spec["min_length"]
        if "pattern" in spec:
            field = forms.RegexField(regex=spec["pattern"], **kwargs)
        else:
            field = forms.CharField(**kwargs)
    elif field_type == "email":
        field = forms.EmailField(**kwargs)
    elif field_type == "boolean":
        field = forms.BooleanField(**kwargs)
    elif field_type == "integer":
        field = forms.IntegerField(**kwargs)
    elif field_type == "choice":
        kwargs["choices"] = _normalize_choices(
            spec.get("choices", []), required
        )
        field = forms.ChoiceField(**kwargs)
    else:
        raise ValueError("Unsupported field type: %s" % field_type)

    widget_attrs = {}
    if field_type == "tel":
        widget_attrs["type"] = "tel"
    if field_type in ("char", "tel") and "pattern" in spec:
        widget_attrs["pattern"] = spec["pattern"]
    if "placeholder" in spec:
        widget_attrs["placeholder"] = spec["placeholder"]
    if "autocomplete" in spec:
        widget_attrs["autocomplete"] = spec["autocomplete"]
    if "attrs" in spec:
        widget_attrs.update(spec["attrs"])
    if widget_attrs:
        field.widget.attrs.update(widget_attrs)
    return field


class OrgSignupForm(SignupForm):
    """Signup form collecting configurable contact and organization fields."""

    def __init__(self, *args, **kwargs):
        super(OrgSignupForm, self).__init__(*args, **kwargs)
        extra_fields = get_configured_extra_fields()
        for name, spec in extra_fields.items():
            self.fields[name] = _build_form_field(name, spec)

        field_order = []
        for candidate in (
            ["username", "email"]
            + list(extra_fields.keys())
            + ["project_name", "setup_network"]
        ):
            if candidate in self.fields and candidate not in field_order:
                field_order.append(candidate)
        self.order_fields(field_order)
