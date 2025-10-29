from django.shortcuts import render
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework import generics, mixins

from .models import Note
from .serializers import NoteSerializer
from .permissions import IsOwner

# Create your views here.

class NotesListCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self,request) : 
        qs = Note.objects.filter(owner = request.user)
        page = request.query_params.get('page')
        paginator = request.parser_context['view'].paginator if hasattr(self, 'paginator') else None

        from rest_framework.pagination import PageNumberPagination
        paginator = PageNumberPagination()
        page_qs = paginator.paginate_queryset(qs, request, view=self)
        serializer = NoteSerializer(page_qs, many=True)
        return paginator.get_paginated_response(serializer.data)

    def post(self, request) :
        serializer = NoteSerializer(data = request.data)
        if serializer.is_valid():
            note = serializer.save(owner = request.user)
            return Response(NoteSerializer(note).data, status=status.HTTP_201_CREATED)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
class NotesListCreateView(mixins.ListModelMixin,mixins.CreateModelMixin,generics.GenericAPIView):
    serializer_classes = [IsAuthenticated] 
    serializer_class = NoteSerializer

    def get_queryset(self):
        qs = Note.objects.filter(owner=self.request.user)
        q = self.request.query_params.get("q")
        if q:
            qs = qs.filter(title__icontains=q)  # <-- fixed lookup
        ordering = self.request.query_params.get("ordering")
        if ordering in ("created_at", "-created_at", "title", "-title"):
            qs = qs.order_by(ordering)
        return qs
    
    def get(self, request, *args, **kwargs):
        return self.list(request, *args, **kwargs)
    
    def post(self,request, *args, **kwargs):
        return self.create(request, *args, **kwargs)
    
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class NoteDetailAPIView(APIView):
    permission_classes = [IsAuthenticated, IsOwner]

    def get_object(self, request, pk):
        note = get_object_or_404(Note, pk = pk) 
        self.check_object_permissions(request, note)
        return note
    
    def get(self, request, pk) : 
        note = self.get_object(request, pk)
        return Response(NoteSerializer(note).data, status=status.HTTP_200_OK)
    
    def put(self, request, pk) :
        note = self.get_object(request, pk)
        serializer = NoteSerializer(instance = note, data = request.data) 
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
    
    def patch(self, request , pk):
        note = self.get_object(request, pk)
        serializer = NoteSerializer(instance = note, data = request.data ,partial = True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
    
    def delete(self, request, pk):
        note = self.get_object(request, pk)
        note.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
class NoteDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = NoteSerializer
    permission_classes = [IsAuthenticated, IsOwner]
    lookup_field = "pk"

    def get_queryset(self):
        return Note.objects.filter(owner = self.request.user)
