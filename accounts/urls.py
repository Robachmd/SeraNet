from django.urls import path

from . import views

urlpatterns = [
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.seeker_dashboard_view, name="seeker_dashboard"),
    path("profile/edit/", views.profile_edit_view, name="profile_edit"),
    # AJAX section saves
    path("dashboard/save-personal/", views.save_personal_info, name="save_personal_info"),
    path("dashboard/save-bio/", views.save_bio, name="save_bio"),
    path("dashboard/save-skills/", views.save_skills, name="save_skills"),
    path("dashboard/save-links/", views.save_links, name="save_links"),
    path("dashboard/save-cv/", views.save_cv, name="save_cv"),
    path("dashboard/upload-photo/", views.upload_photo, name="upload_photo"),
    # Employment CRUD
    path("dashboard/employment/add/", views.add_employment, name="add_employment"),
    path("dashboard/employment/<int:pk>/edit/", views.edit_employment, name="edit_employment"),
    path("dashboard/employment/<int:pk>/delete/", views.delete_employment, name="delete_employment"),
    # Education CRUD
    path("dashboard/education/add/", views.add_education, name="add_education"),
    path("dashboard/education/<int:pk>/edit/", views.edit_education, name="edit_education"),
    path("dashboard/education/<int:pk>/delete/", views.delete_education, name="delete_education"),
    # Portfolio CRUD
    path("dashboard/portfolio/add/", views.add_portfolio, name="add_portfolio"),
    path("dashboard/portfolio/<int:pk>/delete/", views.delete_portfolio, name="delete_portfolio"),
    # Reorder
    path("dashboard/reorder/", views.reorder_items, name="reorder_items"),
]
