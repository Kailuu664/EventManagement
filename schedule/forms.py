from django import forms
from .models import Session, SessionCategory
from events.models import Event, Speaker


class SessionForm(forms.ModelForm):
    class Meta:
        model = Session
        fields = [
            "event",
            "category",
            "title",
            "description",
            "date",
            "start_time",
            "end_time",
            "location",
            "capacity",
            "speakers",
        ]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "capacity": forms.NumberInput(attrs={"readonly": True}),
            "location": forms.TextInput(attrs={"readonly": True}),
            "start_time": forms.TimeInput(attrs={"type": "time"}),
            "end_time": forms.TimeInput(attrs={"type": "time"}),
        }


def clean(self):
    cleaned = super().clean()

    event = cleaned.get("event")
    session_date = cleaned.get("date")
    start = cleaned.get("start_time")
    end = cleaned.get("end_time")

    if event:
        # Force autofill fields
        cleaned["date"] = event.date          # event date
        cleaned["capacity"] = event.capacity
        cleaned["location"] = event.venue      # FIX: venue not location

        # Validate selected date (even though field is autofilled)
        if session_date and session_date < event.date:
            self.add_error(
                "date", "Session date cannot be before the event date.")

        # Time validation
        if start and event.time and start < event.time:
            self.add_error(
                "start_time",
                f"Start time cannot be before the event start time ({event.time})."
            )

        if end and end <= start:
            self.add_error(
                "end_time",
                "End time must be after start time."
            )

    return cleaned
