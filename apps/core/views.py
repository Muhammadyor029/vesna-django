from django.shortcuts import render

def page(request, name='sphere'):
    return render(request, 'layouts/base.html', {'page': name})
