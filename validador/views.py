from django.shortcuts import render, redirect
from django.contrib import messages
from home.views import get_use_request
from home import models

# Create your views here.
def validation_ticket(request):
    context = get_use_request(request)
    if request.method == "POST":
        input_ticket = request.POST.get("input_ticket")

        if not input_ticket:
            messages.info(request, "Informe o código do ingresso antes de validar.")
            return redirect("validation")
        
        try:
            ticket = models.Ticket.objects.get(ticket_id=input_ticket)
            if ticket.status == "validado":
                messages.info(request, "Ingresso já validado antes, tente validar outro.")
                return redirect("validation")
            elif ticket.status == "cancelado":
                messages.info(request, "Ingresso cancelado, tente validar outro.")
                return redirect("validation")
            elif ticket.status == "emitido":
                ticket.status = "validado"
                ticket.save()
                messages.success(request, "Ingresso validado com sucesso.")
                return redirect("validation")
        except models.Ticket.DoesNotExist:
            messages.error(request, "Ingresso não encontrado no sistema.")
        

    return render(request, "validador.html", context)