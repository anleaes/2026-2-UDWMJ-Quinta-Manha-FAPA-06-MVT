
"""
URL configuration for Gymfitapp project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('agendamentos/', include('classbooking.urls', namespace='classbooking')),
    path('avaliacoes/', include('assessment.urls', namespace='assessment')),
    path('', include('core.urls', namespace='core')),
    path('pessoas/', include('person.urls', namespace='person')),
    path('membros/', include('member.urls', namespace='member')),
    path('funcionarios/', include('employee.urls', namespace='employee')),
    path('matriculas/', include('enrollment.urls', namespace='enrollment')),
    path('contratos/', include('contract.urls', namespace='contract')),
    path('pagamentos/', include('payment.urls', namespace='payment')),
    path('modalidades/', include('modality.urls', namespace='modality')),
    path('planos/', include('plan.urls', namespace='plan')),
    path('salas/', include('rooms.urls', namespace='rooms')),
    path('sessoes/', include('class_sessions.urls', namespace='class_sessions')),
    path('contas/', include('django.contrib.auth.urls')),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
