from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth import logout
from django.db.models import Q
from django.template.loader import render_to_string
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.contrib import messages
from . import models
from django.utils import timezone
import uuid
import pdfkit

# Create your views here.
def get_use_request(request):
    user_id = request.session.get("user_id")
    if user_id:
        try:
            user = models.User.objects.select_related("profile").get(id=user_id)
            return {
                'user_id': user.id,
                'user_name': user.name,
                'user_role': user.profile.name,
                'is_authenticated': True
            }
        except models.User.DoesNotExist:
            return {'user_name': '', 'is_authenticated': False}
    return {'user_name': '', 'is_authenticated': False}

def login(request):
    if request.method == "GET":
        return render(request, "login/login.html")
    
    if request.method == "POST":
        login = request.POST.get("login")
        password = request.POST.get("password")

        if not all([login, password]):
            messages.error(request, "Informe seu login e sua senha antes de enviar")
            return redirect("login")
        
        if not login:
            messages.error(request, "Insira seu login")
            return redirect("login")
        
        if models.User.objects.filter(email=login).first() or models.User.objects.filter(cpf=login).first():
            user_login = models.User.objects.filter(email=login).first() or models.User.objects.filter(cpf=login).first()
            if check_password(password, user_login.password):
                request.session['user_id'] = user_login.id
                request.session['user_name'] = user_login.name
                request.session['user_role'] = user_login.profile.name

                messages.success(request, f"Bem vindo {user_login.name}!")
                if user_login.profile.name == "Validador":
                    return redirect("validation")
                else:
                    return redirect("home")
            else:
                messages.error(request, "Senha incorreta")
                return redirect("login")
        else:
            messages.error(request, "Usuário não encontrado")
            return redirect("login")

def logoutView(request):
    logout(request)
    messages.success(request, "Você saiu do sistema.")
    return redirect("login")

def home(request):
    context = get_use_request(request)
    context['events'] = models.Event.objects.all()
    return render(request, "home/home.html", context)

def details_event(request, id_event):
    context = get_use_request(request)

    event = models.Event.objects.get(id=id_event)
    sector = models.Sector.objects.filter(event=event)
    client = None
    search_client = None

    if request.method == "POST" and "client_search" in request.POST:
        input_client = request.POST.get("name")
        if input_client:
            search_client = models.Client.objects.filter(
                Q(name__icontains=input_client)
            )[:10]
            if not search_client:
                messages.info(request, f"Termo {input_client} não encontrado no sistema, cadastre no sistema.")
                return redirect("deteils_event", id_event=id_event)
            else:
                messages.success(request, f"{search_client.count()} encontrado no sistema com nome pesquisado")
        else:
            messages.info(request, "Insira um nome para pesquisa")
            return redirect("deteils_event", id_event=id_event)
    if request.method == "POST" and "client_id" in request.POST:
        client_id = request.POST.get("id_client")
        request.session['client_id'] = client_id
        if client_id:
            client = models.Client.objects.get(id=client_id)
            messages.success(request, f"{client.name} Selecionado")

    context.update({
        'event': event,
        'search_client': search_client,
        'client': client,
        'sectors': sector
    })
    return render(request, "event/deteils_event.html", context)

def buy_ticket(request, id_event):
    context = get_use_request(request)

    event = models.Event.objects.get(id=id_event)
    sector = models.Sector.objects.filter(event=event)
    client = None
    search_client = None

    if request.method == "POST" and "buy_ticket" in request.POST:
        client_id = request.session.get("client_id")
        if not client_id:
            messages.error(request, "Sem cliente selecionado")
        try:
            client = models.Client.objects.get(id=client_id)
        except models.Client.DoesNotExist:
            messages.error(request, "Sem cliente selecionado")
            return redirect("deteils_event", id_event=id_event)
        
        sector_id = request.POST.get("profile")
        amount = int(request.POST.get("ticket"), 0)

        try:
            sector = models.Sector.objects.get(id=sector_id)
        except models.Sector.DoesNotExist:
            messages.error(request, "Setor não existente")
            return redirect("deteils_event", id_event=id_event)
        
        if amount == 0:
            messages.info(request, "Selecione pelo menos um ingresso")
        elif amount > 10:
            messages.info(request, "Limite máximo de ingresso por cliente é 10")
        else:
            tickets = []
            for _ in range(amount):
                ticket = models.Ticket.objects.create(
                    event=event,
                    client=client,
                    sector=sector,
                    ticket_id=str(uuid.uuid4()),
                    date_issue=timezone.now(),
                    status='emitido'
                )
                tickets.append(ticket)
                messages.success(request, "Ingresso gerado")
                return redirect("deteils_event", id_event=id_event)
            del request.session['client_id']

    context.update({
        'event': event,
        'search_client': search_client,
        'client': client,
        'sectors': sector
    })
    return render(request, "event/deteils_event.html", context)

def ticket_generate(request, id_event):
    context = get_use_request(request)
    event = models.Event.objects.get(id=id_event)
    tickets = models.Ticket.objects.filter(event=event)

    context.update({
        'event': event,
        'tickets': tickets
    })
    return render(request, "event/tickets.html", context)

def ticket(request, id_ticket):
    ticket = get_object_or_404(models.Ticket, ticket_id=id_ticket)
    html = render_to_string("event/ticket_generate.html", {'ticket': ticket})

    options = {
        'page-size': 'Letter',
        'margin-top': '0.75in',
        'margin-right': '0.75in',
        'margin-bottom': '0.75in',
        'margin-left': '0.75in',
        'encoding': "UTF-8",
    }
    
    try:
        config = pdfkit.configuration(wkhtmltopdf='C:\\Program Files\\wkhtmltopdf\\bin\\wkhtmltopdf.exe')
        pdf = pdfkit.from_string(html, options=options, configuration=config)
        response = HttpResponse(pdf, mimetype='text/plain')
        response['Content-Disposition'] = f'attachment; filename={ticket.ticket_id}.pdf'
    except ValueError as ve:
        messages.error(request, f"Erro ao emitir ingresso em pdf {str(ve)}")
        return redirect("ticket_generate", id_event=ticket.event.id)


def register_event(request):
    context = get_use_request(request)
    if request.method == "POST":
        name = request.POST.get("name")
        limit_peaple = request.POST.get("limit_peaple")
        date = request.POST.get("date")
        hour = request.POST.get("hour")
        image = request.FILES.get("image")
        description = request.POST.get("decription")

        if not all([name, limit_peaple, date, hour, image, description]):
            messages.info(request, "Todos os campos são obrigatorios")
            return redirect("register_event")
        
        if models.Event.objects.filter(date=date, hour=hour).exists():
            messages.info(request, "Data e horario já reservado")
            return redirect("register_event")
        
        user_id = request.session.get("user_id")
        if not user_id:
            messages.error(request, "Usuário não autenticado")
            return redirect("login")
        
        try: 
            user = models.User.objects.get(id=user_id)
        except models.User.DoesNotExist:
            messages.error(request, "Usuário não encontrado, faça login.")
            return redirect("login")
        
        try:
            new_event = models.Event.objects.create(
                name=name,
                limit_peaple=limit_peaple,
                date=date,
                hour=hour,
                image=image,
                description=description,
                user=user
            )
            new_event.full_clean()
            new_event.save()

            messages.success(request, f"Evento {new_event.name} Cadastrado com sucesso.")
            return redirect("deteils_event", id_event=new_event.id)

        except ValueError as ve:
            messages.error(request, f"Erro ao cadastrar evento: {str(ve)}")
            return redirect("register_event")

    return render(request, "event/register_event.html", context)

def update_event(request, id_event):
    context = get_use_request(request)
    try:
        event = models.Event.objects.get(id=id_event)
    except models.Event.DoesNotExist:
        messages.error(request, "Evento não encontrado")
        return redirect("update_setor", id_event=id_event)

    if request.method == "POST":
        name = request.POST.get("name")
        limit_peaple = request.POST.get("limit_peaple")
        date = request.POST.get("date")
        hour = request.POST.get("hour")
        image = request.FILES.get("image")
        description = request.POST.get("decription")

        if not all([name, limit_peaple, date, hour, description]):
            messages.info(request, "Todos os campos são obrigatorios")
            return redirect("update_setor", id_event=id_event)
        
        if models.Event.objects.filter(date=date, hour=hour).exclude(id=id_event).exists():
            messages.info(request, "Data e horario já reservado")
            return redirect("update_setor", id_event=id_event)
        
        user_id = request.session.get("user_id")
        if not user_id:
            messages.error(request, "Usuário não autenticado")
            return redirect("login")
        
        try: 
            user = models.User.objects.get(id=user_id)
        except models.User.DoesNotExist:
            messages.error(request, "Usuário não encontrado, faça login.")
            return redirect("login")
    
        try:
            event.name = name
            event.limit_peaple = limit_peaple
            event.date = date
            event.hour = hour
            if image:
                event.image = image
            event.description = description
            event.user = user

            event.full_clean()
            event.save()

            messages.success(request, f"{event.name} atualizado com sucesso")
            return redirect("deteils_event", id_event=event.id)
        
        except ValueError as ve:
            messages.error(request, f"Erro ao atualizar evento: {str(ve)}")
            return redirect("update_setor", id_event=id_event)

    context["event"] = event
    return render(request, "event/update_event.html", context)

def delete_event(request, id_event):
    try:
        event = models.Event.objects.get(id=id_event)
        if request.method == "POST":
            event.delete()
            messages.success(request, "Evento apagado com sucesso")
            return redirect("home")
        context = {
            'event': event,
            **get_use_request(request)
        }
        return render(request, "event/delete_event.html", context)
    except models.Event.DoesNotExist:
        messages.error(request, "Erro ao apagar evento")

def register_client(request, id_event):
    context = get_use_request(request)
    context['event'] = models.Event.objects.get(id=id_event)
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        cpf = request.POST.get("cpf")

        if not all([name, email, cpf]):
            messages.error(request, "Todos os campos são obrigatórios")
            return redirect("register_client", id_event=id_event)

        if models.Client.objects.filter(cpf=cpf).exists():
            messages.error(request, "CPF já cadastrado")
            return redirect("register_client", id_event=id_event)
        
        if models.Client.objects.filter(email=email).exists():
            messages.error(request, "email já cadastrado")
            return redirect("register_client", id_event=id_event)
        
        try:
            new_event = models.Client.objects.create(
                name=name,
                email=email,
                cpf=cpf
            )
            new_event.full_clean()
            new_event.save()

            messages.success(request, "Cliente cadastrado com sucesso")
            return redirect("deteils_event", id_event=id_event)
        except ValueError as ve:
            messages.error(request, f"Erro ao cadastrar cliente: {str(ve)}")
            return redirect("register_client", id_event=id_event)

    return render(request, "event/client.html", context)

def list_sector(request, id_event):
    context = get_use_request(request)
    event = models.Event.objects.get(id=id_event)
    sector = models.Sector.objects.filter(event=event)

    context.update({
        'sectors': sector,
        'event': event
    })
    return render(request, "sector/list_sector.html", context)

def register_sector(request):
    context = get_use_request(request)
    if request.method == "POST":
        name = request.POST.get("name")
        price = request.POST.get("price")
        limit_ticket = request.POST.get("limit_peaple")
        id_event = request.POST.get("profile")

        if not all([name, price, limit_ticket, id_event]):
            messages.info(request, "Todos os campos são obrigatorios")
            return redirect("register_sector")
        
        try:
            event = models.Event.objects.get(id=id_event)
        except models.Event.DoesNotExist:
            messages.error(request, "Evento não encontrado")
            return redirect("register_sector")
        
        try:
            new_sector = models.Sector.objects.create(
                name=name,
                price=price,
                limit_ticket=limit_ticket,
                event=event
            )
            new_sector.full_clean()
            new_sector.save()

            messages.success(request, f"{new_sector.name} cadastrado com sucesso")
            return redirect("list_sector", id_event=new_sector.event.id)
        except ValueError as ve:
            messages.error(request, f"Erro ao cadastrar o setor: {str(ve)}")
            return redirect("register_sector")

    context['events'] = models.Event.objects.all()
    return render(request, "sector/register_setor.html", context)

def update_sector(request, id_sector):
    context = get_use_request(request)
    sector = models.Sector.objects.get(id=id_sector)

    if request.method == "POST":
        name = request.POST.get("name")
        price = request.POST.get("price")
        limit_ticket = request.POST.get("limit_peaple")
        id_event = request.POST.get("profile")

        if not all([name, price, limit_ticket, id_event]):
            messages.info(request, "Todos os campos são obrigatorios")
            return redirect("update_sector", id_sector=id_sector)
        
        try:
            event = models.Event.objects.get(id=id_event)
        except models.Event.DoesNotExist:
            messages.error(request, "Evento não encontrado")
            return redirect("register_sector")
        
        try:
            sector.name = name
            sector.price = price
            sector.limit_ticket = limit_ticket
            sector.event = event

            sector.full_clean()
            sector.save()

            messages.success(request, f"Setor {sector.name} atualizado com sucesso.")
            return redirect("list_sector", id_event=sector.event.id)
        except ValueError as ve:
            messages.error(request, f"Erro ao atualizar o setor: {str(ve)}")

    context['sector'] = sector
    context['events'] = models.Event.objects.all()
    return render(request, "sector/update_sector.html", context)

def delete_sector(request, id_sector):
    sector = models.Sector.objects.get(id=id_sector)
    try:
        if request.method == "POST":
            sector.delete()
            messages.success(request, "Setor apagado do sistema")
            return redirect("list_sector", id_event=sector.event.id)
        context = {
            'sector': sector,
            **get_use_request(request)
        }
        return render(request, "sector/delete_sector.html", context)
    except models.Sector.DoesNotExist:
        messages.error(request, "Setor não encontrado")
        return redirect("list_sector", id_event=sector.event.id)

def list_user(request):
    context = get_use_request(request)

    list_user = models.User.objects.all()
    context['list_user'] = list_user
    return render(request, "user/list_user.html", context)

def register_user(request):
    context = get_use_request(request)
    context['profiles'] = models.Profile.objects.all()

    if request.method == "POST":
        name_user = request.POST.get("name")
        email_user = request.POST.get("email")
        cpf_user = request.POST.get("cpf")
        id_profile = request.POST.get("profile")
        password = request.POST.get("password")
        conf_password = request.POST.get("password2")

        if not all([name_user, email_user, cpf_user, id_profile, password, conf_password]):
            messages.info(request, "Insira dados nos campos antes de enviar")
            return redirect("register_user")

        if models.User.objects.filter(cpf=cpf_user).exists():
            messages.info(request, "CPF já cadastrado")
            return redirect("register_user")
        
        if models.User.objects.filter(email=email_user).exists():
            messages.info(request, "Email já cadastrado")
            return redirect("register_user")
        
        if password != conf_password:
            messages.info(request, "As senhas não coincidem")
            return redirect("register_user")
        
        try:
            profile = models.Profile.objects.get(id=id_profile)
        except models.Profile.DoesNotExist:
            messages.error(request, "Perfil não existente")
            return redirect("register_user")
        
        try:
            hashers = make_password(password)
            new_user = models.User.objects.create(
                name=name_user,
                email=email_user,
                password=hashers,
                cpf=cpf_user,
                profile=profile
            )
            new_user.full_clean()
            new_user.save()

            messages.success(request, f"Usuário {new_user.name} cadastrado com sucesso.")
            return redirect("list_user")
        
        except ValueError as ve:
            messages.error(request, f"Erro ao cadatrar novo usuário: {str(ve)}")
            return redirect("register_user")
        
    return render(request, "user/register_user.html", context)

def update_user(request, id_user):
    context = get_use_request(request)
    try:
        user = models.User.objects.get(id=id_user)
    except models.User.DoesNotExist:
        messages.error(request, "Usuário não encontrado")
        return redirect("list_user")
    
    if request.method == "POST":
        name_user = request.POST.get("name")
        email_user = request.POST.get("email")
        cpf_user = request.POST.get("cpf")
        id_profile = request.POST.get("profile")

        if not all([name_user, email_user, cpf_user, id_profile]):
            messages.info(request, "Insira dados nos campos antes de enviar")
            return redirect("update_user", id_user=id_user)

        if models.User.objects.filter(cpf=cpf_user).exclude(id=id_user).exists():
            messages.info(request, "CPF já cadastrado")
            return redirect("update_user", id_user=id_user)
        
        if models.User.objects.filter(email=email_user).exclude(id=id_user).exists():
            messages.info(request, "Email já cadastrado")
            return redirect("update_user", id_user=id_user)
        
        try:
            profile = models.Profile.objects.get(id=id_profile)
        except models.Profile.DoesNotExist:
            messages.error(request, "Perfil não existente")
            return redirect("update_user", id_user=id_user)
        
        try:
            user.name = name_user
            user.email = email_user
            user.cpf = cpf_user
            user.profile = profile  

            user.full_clean()
            user.save()

            messages.success(request, f"Usuário {user.name} atualizado")
            return redirect("list_user")
        except ValueError as ve:
            messages.error(request, f"Erro ao atualizar cadastro do usuário: {str(ve)}")
            return redirect("update_user", id_user=id_user)
    
    context.update({
        'user': user,
        'profiles': models.Profile.objects.all()
    })
    return render(request, "user/update_user.html", context)

def delete_user(request, id_user):
    try:
        user = models.User.objects.get(id=id_user)
        if request.method == "POST":
            user.delete()
            messages.success(request, "Usuário apagado do sistema")
            return redirect("list_user")
        context = {
            'user': user,
            **get_use_request(request)
        }
        return render(request, "user/delete_user.html", context)
    except models.User.DoesNotExist:
        messages.error(request, "Usuário não encontrado")
        return redirect("list_user")