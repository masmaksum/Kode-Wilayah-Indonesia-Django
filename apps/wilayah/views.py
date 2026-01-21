from django.shortcuts import render


def index(request):
    """Homepage dengan cascading dropdown dan peta."""
    return render(request, 'wilayah/index.html')
