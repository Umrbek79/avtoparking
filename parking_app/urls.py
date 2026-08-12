"""
URL configuration for parking project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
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
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from parking.views import *


router = DefaultRouter()
urlpatterns = [
    path('', root_view, name='root'),
    path('api/', include(router.urls)),
    path('admin/', admin.site.urls),
    # JarimaMaydon
    # path('jarima-maydon/', list_jarima_maydon, name='list_jarima_maydon'),
    # path('jarima-maydon/create/', create_jarima_maydon, name='create_jarima_maydon'),
    # path('jarima-maydon/<int:pk>/', retrieve_jarima_maydon, name='retrieve_jarima_maydon'),
    # path('jarima-maydon/<int:pk>/update/', update_jarima_maydon, name='update_jarima_maydon'),
    # path('jarima-maydon/<int:pk>/delete/', delete_jarima_maydon, name='delete_jarima_maydon'),

    path('api/viloyat/', list_viloyat, name='list_viloyat'),
    path('api/tumanshahar/', list_tumanshahar, name='list_tumanshahar'),
    path('api/tumanshaharall/', list_tumanshaharall, name='list_tumanshaharall'),
    path('api/tipavto/', list_tipavto, name='list_tipavto'),
    path('api/modelavto/', list_modelavto, name='list_modelavto'),

    path('jarima-maydon/', jarima_maydon_view, name='jarima_maydon_view'),
    path('api/jarima-maydon/', jarima_maydon_list_create, name='jarima_maydon_list_create'),

    path('api/jarima-maydon/<int:pk>/', jarima_maydon_update_delete, name='jarima_maydon_update_delete'),

    path('login/', login_page, name='login'),
    path('api/auth/login/', login_api, name='login_api'),
    path('api/auth/logout/', logout_api, name='logout_api'),
    path('api/auth/user/', get_current_user, name='get_current_user'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('dashboard/tarif/<int:maydon_id>/', tarif_list_page, name='tarif_list_page'),
    path('api/devices/', devices_api, name='devices_api'),
    path('devices/<int:maydon_id>/', device_list_page, name='device_list_page'),
    path('api/anprdata/', ANPRDataView.as_view(), name='anpr_data'),
    path('api/devices/<int:pk>/', device_detail_api, name='device_detail_api'),
    path('api/tarif/', tarif_list_create, name='tarif_list_create'),
    path('api/tarif/<int:pk>/', tarif_update_delete, name='tarif_update_delete'),
    path('owner-dashboard/', owner_dashboard_view, name='owner_dashboard'),
    path('api/my-maydon/', my_maydon, name='my_maydon'),
    path('api/my-avtos/', my_avtos, name='my_avtos'),
    path('api/my-avtos/<int:pk>/', my_avtos_detail, name='my_avtos_detail'),
    path('api/my-exited-avtos/', my_exited_avtos, name='my_exited_avtos'),
    path('api/users/', users_api, name='users_api'),
    path('api/users/<int:pk>/', user_detail_api, name='user_detail_api'),
    path('api/groups/', groups_api, name='groups_api'),
    path('api/pay/', pay_api, name='pay_api'),
    path('api/oplata-history/', oplata_history_api, name='oplata_history_api'),
    path('api/oplata-history-all/', oplata_history_all_api, name='oplata_history_all_api'),
    path('api/exit-avto/', exit_avto_api, name='exit_avto_api'),
    path('api/avto-exit-status/<int:avto_id>/', avto_exit_status_api, name='avto_exit_status_api'),
    path('api/ruxsat-history/', ruxsat_history_api, name='ruxsat_history_api'),
    path('api/polzovatel/', polzovatel_list_create, name='polzovatel_list_create'),
    path('api/polzovatel/<int:pk>/', polzovatel_detail_api, name='polzovatel_detail_api'),
    path('polzovatel/', polzovatel_list_page, name='polzovatel_list_page'),
    
    # Parking Sessions API (camera logic handled via ANPRDataView)
    path('api/last-anpr-event/', last_anpr_event_api, name='last_anpr_event_api'),
    path('api/exit-stream/', exit_event_stream, name='exit_event_stream'),
    path('api/new-exits/', new_exits_api, name='new_exits_api'),
    path('api/parking-sessions/', parking_sessions_api, name='parking_sessions_api'),
    path('api/parking-sessions/<int:session_id>/', parking_session_detail_api, name='parking_session_detail_api'),
    path('api/parking-sessions/export/', parking_sessions_export_excel, name='parking_sessions_export_excel'),
    path('parking-sessions/', parking_sessions_page, name='parking_sessions_page'),
    path('api/paid-tarif/', paid_tarif_list_create, name='paid_tarif_list_create'),
    path('api/paid-tarif/<int:pk>/', paid_tarif_update_delete, name='paid_tarif_update_delete'),
    path('api/vip-nomer/', vip_nomer_api, name='vip_nomer_api'),
    path('api/vip-nomer/<int:pk>/', vip_nomer_detail_api, name='vip_nomer_detail_api'),
    path('api/vip-nomer/export/', vip_export_allowlist, name='vip_export_allowlist'),
    path('api/paid-tarif-admin/', paid_tarif_by_parking, name='paid_tarif_by_parking'),
    path('api/paid-tarif-admin/<int:pk>/', paid_tarif_by_parking_detail, name='paid_tarif_by_parking_detail'),
    path('api/parking-sessions/<int:session_id>/confirm-payment/', confirm_payment, name='confirm_payment'),
    path('api/parking-sessions/<int:session_id>/free/', free_session_api, name='free_session'),
    path('api/parking-sessions/<int:session_id>/blacklist-and-free/', blacklist_free_session_api, name='blacklist_free_session'),
    path('api/blacklist/', blacklist_api, name='blacklist_api'),
    path('api/blacklist/<int:pk>/', blacklist_detail_api, name='blacklist_detail_api'),
    path('api/parking-settings/', parking_settings_api, name='parking_settings_api'),
    path('regional-dashboard/', regional_dashboard_view, name='regional_dashboard'),
    path('api/regional-stats/', regional_stats_api, name='regional_stats_api'),
    path('api/regional-stats/export/', regional_stats_export_excel, name='regional_stats_export'),
    path('api/regional/parking/<int:parking_id>/device-status/', parking_device_status_api, name='parking_device_status_api'),
    path('api/regional/device/<int:device_id>/status-history/', device_status_history_api, name='device_status_history_api'),
    path('api/regional/device/<int:device_id>/status-history/export/', device_history_export_excel, name='device_history_export_excel'),
    path('api/viloyat-list/', viloyat_list_api, name='viloyat_list_api'),

    # Абонементы
    path('api/abonement/', abonement_api, name='abonement_api'),
    path('api/abonement/expiring/', abonement_expiring_api, name='abonement_expiring_api'),
    path('api/abonement/<int:pk>/', abonement_detail_api, name='abonement_detail_api'),
    path('api/abonement/<int:pk>/send-sms/', abonement_sms_send, name='abonement_sms_send'),
    path('subscriptions/', abonement_page, name='abonement_page'),
    path('download/chrome-shortcut/', download_chrome_shortcut, name='download_chrome_shortcut'),

    # Global VIP
    path('api/global-vip/', global_vip_list_api, name='global_vip_list_api'),
    path('api/global-vip/<int:pk>/', global_vip_detail_api, name='global_vip_detail_api'),

    # Parking integrations
    path('api/parking-integrations/', parking_integration_list_api, name='parking_integration_list'),
    path('api/parking-integrations/<int:pk>/', parking_integration_detail_api, name='parking_integration_detail'),

    # Integration test
    path('dashboard/integration-test/<int:parking_id>/', integration_test_page, name='integration_test_page'),
    path('api/integration-proxy/', integration_proxy_api, name='integration_proxy_api'),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT) \
  + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
