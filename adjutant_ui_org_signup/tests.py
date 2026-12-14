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

from unittest import mock

from django.test import override_settings
from django.test import SimpleTestCase
from django.utils.safestring import SafeString

from adjutant_ui_org_signup.forms import OrgSignupForm


class OrgSignupFormTests(SimpleTestCase):

    def test_required_and_optional_fields(self):
        form = OrgSignupForm(mock.Mock())
        self.assertTrue(form.fields['first_name'].required)
        self.assertTrue(form.fields['last_name'].required)
        self.assertTrue(form.fields['organization'].required)
        self.assertFalse(form.fields['job_title'].required)
        self.assertFalse(form.fields['phone'].required)
        self.assertEqual(form.fields['phone'].widget.attrs.get('type'), 'tel')
        self.assertEqual(
            form.fields['first_name'].widget.attrs.get('autocomplete'),
            'given-name',
        )
        self.assertEqual(
            form.fields['last_name'].widget.attrs.get('autocomplete'),
            'family-name',
        )
        self.assertEqual(
            form.fields['organization'].widget.attrs.get('autocomplete'),
            'organization',
        )
        self.assertEqual(
            form.fields['job_title'].widget.attrs.get('autocomplete'),
            'organization-title',
        )
        self.assertEqual(
            form.fields['phone'].widget.attrs.get('autocomplete'),
            'tel',
        )

    @override_settings(USERNAME_IS_EMAIL=False)
    def test_field_order_with_username(self):
        form = OrgSignupForm(mock.Mock())
        self.assertEqual(
            list(form.fields.keys()),
            [
                'username',
                'email',
                'first_name',
                'last_name',
                'organization',
                'job_title',
                'phone',
                'project_name',
                'setup_network',
            ],
        )

    @override_settings(USERNAME_IS_EMAIL=True)
    def test_field_order_username_is_email(self):
        form = OrgSignupForm(mock.Mock())
        self.assertNotIn('username', form.fields)
        self.assertEqual(
            list(form.fields.keys()),
            [
                'email',
                'first_name',
                'last_name',
                'organization',
                'job_title',
                'phone',
                'project_name',
                'setup_network',
            ],
        )

    @override_settings(USERNAME_IS_EMAIL=True)
    @mock.patch('adjutant_ui.api.adjutant.signup_submit')
    def test_handle_submits_extended_data(self, mock_submit):
        mock_submit.return_value = mock.Mock(ok=True, status_code=202)
        request = mock.Mock()
        data = {
            'email': 'alice@example.com',
            'first_name': 'Alice',
            'last_name': 'Smith',
            'organization': 'Acme Corp',
            'job_title': '',
            'phone': '',
            'project_name': 'acme-demo',
            'setup_network': True,
        }
        form = OrgSignupForm(request, data=data)
        self.assertTrue(form.is_valid())

        result = form.handle(request, form.cleaned_data)

        self.assertTrue(result)
        mock_submit.assert_called_once_with(request, form.cleaned_data)

    @override_settings(
        USERNAME_IS_EMAIL=True,
        ADJUTANT_ORG_SIGNUP_EXTRA_FIELDS={
            'company_name': {
                'type': 'char',
                'required': True,
                'min_length': 2,
                'max_length': 100,
            },
            'country': {
                'type': 'choice',
                'label': 'Country',
                'required': True,
                'choices': ['DE', 'NZ'],
            },
            'phone': {
                'type': 'tel',
                'required': False,
                'pattern': r'^\+?[0-9\s().-]{7,25}$',
                'placeholder': '+49 89 12345678',
                'autocomplete': 'tel-national',
                'attrs': {'title': 'Enter a valid phone number'},
            },
            'newsletter': {
                'type': 'boolean',
                'required': False,
            },
        },
    )
    @mock.patch('adjutant_ui.api.adjutant.signup_submit')
    def test_custom_extra_fields_validation_and_submit(self, mock_submit):
        mock_submit.return_value = mock.Mock(ok=True, status_code=202)
        request = mock.Mock()
        unbound = OrgSignupForm(request)
        self.assertEqual(unbound.fields['company_name'].label, 'Company Name')
        self.assertEqual(
            unbound.fields['phone'].widget.attrs.get('type'), 'tel'
        )
        self.assertEqual(
            unbound.fields['phone'].widget.attrs.get('pattern'),
            r'^\+?[0-9\s().-]{7,25}$',
        )
        self.assertEqual(
            unbound.fields['phone'].widget.attrs.get('placeholder'),
            '+49 89 12345678',
        )
        self.assertEqual(
            unbound.fields['phone'].widget.attrs.get('autocomplete'),
            'tel-national',
        )
        self.assertEqual(
            unbound.fields['phone'].widget.attrs.get('title'),
            'Enter a valid phone number',
        )
        self.assertEqual(
            list(unbound.fields.keys()),
            [
                'email',
                'company_name',
                'country',
                'phone',
                'newsletter',
                'project_name',
                'setup_network',
            ],
        )

        invalid = OrgSignupForm(
            request,
            data={
                'email': 'alice@example.com',
                'company_name': 'A',
                'country': 'FR',
                'phone': 'bad',
                'project_name': 'acme-demo',
            },
        )
        self.assertFalse(invalid.is_valid())
        self.assertIn('company_name', invalid.errors)
        self.assertIn('country', invalid.errors)
        self.assertIn('phone', invalid.errors)

        valid = OrgSignupForm(
            request,
            data={
                'email': 'alice@example.com',
                'company_name': 'Acme',
                'country': 'DE',
                'phone': '',
                'newsletter': True,
                'project_name': 'acme-demo',
                'setup_network': True,
            },
        )
        self.assertTrue(valid.is_valid(), valid.errors)
        self.assertTrue(valid.handle(request, valid.cleaned_data))
        mock_submit.assert_called_once_with(request, valid.cleaned_data)

    @override_settings(
        USERNAME_IS_EMAIL=True,
        ADJUTANT_ORG_SIGNUP_EXTRA_FIELDS={},
    )
    def test_empty_extra_fields_uses_base_fields_only(self):
        form = OrgSignupForm(mock.Mock())
        self.assertEqual(
            list(form.fields.keys()),
            ['email', 'project_name', 'setup_network'],
        )

    @override_settings(
        USERNAME_IS_EMAIL=True,
        ADJUTANT_ORG_SIGNUP_EXTRA_FIELDS={
            'privacy_agreed': {
                'type': 'boolean',
                'label': 'I have read and agree to the {link}',
                'link_text': 'Privacy Policy',
                'link_url': 'https://example.com/privacy',
                'required': True,
            },
            'terms_agreed': {
                'type': 'boolean',
                'label': 'Accept <Terms>',
                'link_url': 'https://example.com/terms',
                'required': False,
            },
        },
    )
    def test_boolean_consent_field_with_policy_link(self):
        request = mock.Mock()
        unbound = OrgSignupForm(request)

        privacy_label = unbound.fields['privacy_agreed'].label
        self.assertIsInstance(privacy_label, SafeString)
        self.assertEqual(
            str(privacy_label),
            'I have read and agree to the '
            '<a href="https://example.com/privacy" '
            'target="_blank" rel="noopener noreferrer">Privacy Policy</a>',
        )

        terms_label = unbound.fields['terms_agreed'].label
        self.assertIsInstance(terms_label, SafeString)
        self.assertIn('Accept &lt;Terms&gt;', str(terms_label))
        self.assertIn(
            '<a href="https://example.com/terms" '
            'target="_blank" rel="noopener noreferrer">'
            'https://example.com/terms</a>',
            str(terms_label),
        )

        unchecked = OrgSignupForm(
            request,
            data={
                'email': 'alice@example.com',
                'privacy_agreed': False,
                'project_name': 'acme-demo',
            },
        )
        self.assertFalse(unchecked.is_valid())
        self.assertIn('privacy_agreed', unchecked.errors)

        checked = OrgSignupForm(
            request,
            data={
                'email': 'alice@example.com',
                'privacy_agreed': True,
                'project_name': 'acme-demo',
            },
        )
        self.assertTrue(checked.is_valid(), checked.errors)
