from django.shortcuts import render, redirect
from django.contrib import messages
from home.views import get_use_request
from home import models
import matplotlib.pyplot as plt
import numpy as np

# Create your views here.
def dashboard(request):
    context = get_use_request(request)
    event = None

    if request.method == "POST":
        input_event = request.POST.get("name_event")
        if not input_event:
            messages.error(request, "Informe o nome do evento")
            return redirect("dashboard")
        
        try:
            event = models.Event.objects.get(name=input_event)
        except models.Event.DoesNotExist:
            messages.error(request, "Evento não encontrado")
            return redirect("dashboard")
    
    context.update({
        'event': event,
    })

    return render(request, "dash.html", context)