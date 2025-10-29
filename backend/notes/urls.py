from django.urls import path
from .views import *


urlpatterns = [
    # path('notes/', NotesListCreateAPIView.as_view(), name='notes_list_create'),
    # path('notes/<int:pk>/', NoteDetailAPIView.as_view(), name='note_detail')
    path('notes/', NotesListCreateView.as_view(), name='notes_list_create'),
    path('notes/<int:pk>/', NoteDetailView.as_view(), name='note_detail'),

]
