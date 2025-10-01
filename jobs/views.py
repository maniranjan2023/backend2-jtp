from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
from .models import Job
from .serializers import JobSerializer

def split_multi(val):
    return [v.strip() for v in val.split(";") if v.strip()]

class JobListView(APIView):
    def get(self, request):
        queryset = Job.objects.all()
        # Filtering
        for field in ['companyName', 'title', 'location','sector','companySize']:
            value = request.GET.get(field)
            if value:
                values = split_multi(value)
                q = Q()
                for v in values:
                    q |= Q(**{f"{field}__icontains": v})
                queryset = queryset.filter(q)
        # Search keyword (multi-; case-insensitive across all fields)
        search = request.GET.get('search')
        if search:
            keywords = split_multi(search)
            q = Q()
            for kw in keywords:
                for field in Job._meta.fields:
                    fname = field.name
                    q |= Q(**{f"{fname}__icontains": kw})
            queryset = queryset.filter(q)
        # Pagination
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 50))
        total = queryset.count()
        start = (page - 1) * page_size
        end = start + page_size
        queryset = queryset[start:end]
        serializer = JobSerializer(queryset, many=True)
        return Response({
            "results": serializer.data,
            "total": total,
            "page": page,
            "page_size": page_size,
        }, status=status.HTTP_200_OK)
