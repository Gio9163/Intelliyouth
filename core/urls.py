from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # User Management
    path('users/', views.user_list, name='user_list'),
    path('users/add/', views.add_user, name='add_user'),

    # Youth Management
    path('youth/', views.youth_list, name='youth_list'),
    path('youth/add/', views.add_youth, name='add_youth'),
    path('youth/<int:youth_id>/', views.view_youth, name='view_youth'),
    path('youth/<int:youth_id>/edit/', views.edit_youth, name='edit_youth'),
    path('youth/<int:youth_id>/delete/', views.delete_youth, name='delete_youth'),
    path('youth/<int:youth_id>/add-application/', views.add_application, name='add_application'),
    path('youth/<int:youth_id>/print/', views.print_youth_biodata, name='print_youth'),
    
    # AI Features
    path('ai/dashboard/', views.ai_dashboard, name='ai_dashboard'),
    path('ai/test-pipeline/', views.test_ai_pipeline, name='test_ai_pipeline'),
    path('ai/youth/<int:youth_id>/needs/', views.youth_needs_analysis, name='youth_needs_analysis'),
    path('ai/system-report/', views.system_ai_report, name='system_ai_report'),
    path('ai/community-trends/', views.community_trends, name='community_trends'),
    
    # Recommendations
    path('recommendations/', views.view_recommendations, name='view_recommendations'),
    path('recommendations/generate/', views.generate_recommendations, name='generate_recommendations'),
    path('programs/<int:program_id>/signoff/', views.program_signoff, name='program_signoff'),
    
    # Programs
    path('programs/', views.program_list, name='program_list'),
    path('programs/<int:program_id>/', views.view_program, name='view_program'),
    path('programs/add/', views.add_program, name='add_program'),
    path('programs/<int:program_id>/edit/', views.edit_program, name='edit_program'),
    path('programs/<int:program_id>/delete/', views.delete_program, name='delete_program'),
    
    # Analytics
    path('analytics/', views.analytics_dashboard, name='analytics'),
    
    # System Status
    path('system/status/', views.system_status, name='system_status'),
    
    # Search
    path('youth/search/', views.search_youth, name='search_youth'),
    path('youth/import/', views.import_youth_csv, name='import_youth_csv'),
    
    # Export
    path('export/recommendations/pdf/', views.export_recommendations_pdf, name='export_recommendations_pdf'),
    path('export/recommendations/excel/', views.export_recommendations_excel, name='export_recommendations_excel'),
    path('export/youth/pdf/', views.export_youth_pdf, name='export_youth_pdf'),
    path('export/youth/excel/', views.export_youth_excel, name='export_youth_excel'),
    path('export/system/pdf/', views.export_system_report_pdf, name='export_system_report_pdf'),
    path('export/system/excel/', views.export_system_report_excel, name='export_system_report_excel'),
    path('export/analytics/excel/', views.export_analytics_excel, name='export_analytics_excel'),
    
    # Help & Documentation
    path('help/guide/', views.help_guide, name='help_guide'),
    path('help/faq/', views.help_faq, name='help_faq'),
    path('help/contact/', views.help_contact, name='help_contact'),
    path('help/about/', views.help_about, name='help_about'),
    
    # Test
    path('test/', views.test_view, name='test'),
]