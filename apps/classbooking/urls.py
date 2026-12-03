from django.urls import path
from . import views

app_name = 'classbooking'

urlpatterns = [
    path('listar/', views.list_class_bookings, name='list_class_bookings'),
    path('adicionar/', views.add_class_booking, name='add_class_booking'),
    path('editar/<int:pk>/', views.edit_class_booking, name='edit_class_booking'),
    path('excluir/<int:pk>/', views.delete_class_booking, name='delete_class_booking'),
    path('agendar/<int:id_session>/', views.book_session, name='book_session'),
]