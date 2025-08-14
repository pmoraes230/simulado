from django.urls import path
from . import views

urlpatterns = [
    path("", views.login, name="login"),
    path("logout/", views.logoutView, name="logout"),
    path("home/", views.home, name="home"),

    # EVENT
    path("deteils_event/<int:id_event>/", views.details_event, name="deteils_event"),
    path("buy_ticket/<int:id_event>/", views.buy_ticket, name="buy_ticket"),
    path("register_event/", views.register_event, name="register_event"),
    path("update_event/<int:id_event>/", views.update_event, name="update_setor"),
    path("delete_event/<int:id_event>/", views.delete_event, name="delete_event"),
    path("register_client/<int:id_event>/", views.register_client, name="register_client"),
    path("ticket_generate/<int:id_event>/", views.ticket_generate, name="ticket_generate"),
    path("ticket/<str:id_ticket>/", views.ticket, name="ticket"),
    
    # USER
    path("list_user/", views.list_user, name="list_user"),
    path("register_user/", views.register_user, name="register_user"),
    path("update_user/<int:id_user>/", views.update_user, name="update_user"),
    path("delete_user/<int:id_user>/", views.delete_user, name="delete_user"),

    # SECTOR
    path("list_sector/<int:id_event>/", views.list_sector, name="list_sector"),
    path("register_setor/", views.register_sector, name="register_sector"),
    path("update_sector/<int:id_sector>/", views.update_sector, name="update_sector"),
    path("delete_sector/<int:id_sector>/", views.delete_sector, name="delete_sector")
]
