# events/forms.py
from django import forms
from .models import Speaker, ExpertiseTag, Event
from schedule.models import Session


class SpeakerForm(forms.ModelForm):
    expertise = forms.ModelMultipleChoiceField(
        queryset=ExpertiseTag.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple
    )

    sessions = forms.ModelMultipleChoiceField(
        queryset=Session.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False
    )

    class Meta:
        model = Speaker
        fields = ['name', 'contact', 'bio', 'expertise']
        widgets = {
            'expertise': forms.CheckboxSelectMultiple(),
            'bio': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_name(self):
        name = self.cleaned_data.get('name', '').strip()
        if not name:
            raise forms.ValidationError("Speaker name is required.")
        return name

    def clean_contact(self):
        contact = self.cleaned_data.get('contact', '').strip()
        if not contact:
            raise forms.ValidationError("Contact is required.")
        if len(contact) > 50:
            raise forms.ValidationError("Contact field too long.")
        return contact

    sessions = forms.ModelMultipleChoiceField(
        queryset=Session.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple
    )
