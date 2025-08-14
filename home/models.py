from django.db import models


class Client(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    name = models.CharField(max_length=45)
    email = models.CharField(unique=True, max_length=80)
    cpf = models.CharField(db_column='CPF', unique=True, max_length=11)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'client'

    def __str__(self):
        return self.name


class Event(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    name = models.CharField(max_length=80)
    limit_peaple = models.IntegerField()
    date = models.DateField()
    hour = models.TimeField()
    image = models.ImageField(upload_to="event")
    description = models.TextField()
    user = models.ForeignKey('User', models.DO_NOTHING, db_column='user_ID')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'event'

    def __str__(self):
        return self.name


class Profile(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    name = models.CharField(max_length=45)

    class Meta:
        managed = False
        db_table = 'profile'

    def __str__(self):
        return self.name

class Sector(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    name = models.CharField(max_length=45)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    limit_ticket = models.IntegerField()
    event = models.ForeignKey(Event, models.DO_NOTHING, db_column='event_ID')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'sector'

    def __str__(self):
        return self.name

class Ticket(models.Model):
    event = models.ForeignKey(Event, models.DO_NOTHING, db_column='event')
    client = models.ForeignKey(Client, models.DO_NOTHING, db_column='client')
    sector = models.ForeignKey(Sector, models.DO_NOTHING, db_column='sector')
    ticket_id = models.CharField(primary_key=True, max_length=45)
    date_issue = models.DateTimeField()
    status = models.CharField(max_length=9)

    class Meta:
        managed = False
        db_table = 'ticket'

    def __str__(self):
        return f"Ingresso gerado para o cliente {self.client.name} no evento {self.event.name}"

class User(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    name = models.CharField(max_length=45)
    email = models.CharField(unique=True, max_length=80)
    password = models.CharField(unique=True, max_length=140)
    cpf = models.CharField(db_column='CPF', unique=True, max_length=11)  # Field name made lowercase.
    profile = models.ForeignKey(Profile, models.DO_NOTHING, db_column='profile_ID')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'user'

    def __str__(self):
        return self.name
