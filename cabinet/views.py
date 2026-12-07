from django.shortcuts import render, redirect
from django.utils import timezone


def get_theme(request):
    return request.session.get('theme','dark' if request.COOKIES.get('dark_theme') == 'true' else 'light')


def home(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()

        if name:
            request.session['name'] = name

    last_visit = request.session.get('last_visit')

    if last_visit is None:
        last_visit = 'Це ваш перший візит!'
    else:
        last_visit = last_visit

    request.session['last_visit'] = timezone.localtime().strftime('%d.%m.%Y %H:%M:%S')

    context = {
        'name': request.session.get('name', ''),
        'last_visit': last_visit,
        'theme': get_theme(request),
    }

    response = render(request, 'cabinet/home.html', context)

    if get_theme(request) == 'dark':
        response.set_cookie('dark_theme', 'true')
    else:
        response.delete_cookie('dark_theme')

    return response


def tasks(request):
    if 'tasks' not in request.session:
        request.session['tasks'] = []

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add':
            task_name = request.POST.get('task', '').strip()

            if task_name:
                task_list = request.session['tasks']
                task_list.append({'id': max([task['id'] for task in task_list],default=0) + 1,'name': task_name})

                request.session['tasks'] = task_list

        elif action == 'delete':
            task_id = int(request.POST.get('task_id', 0))

            task_list = request.session['tasks']

            request.session['tasks'] = [
                task for task in task_list
                if task['id'] != task_id
            ]

        return redirect('tasks')

    context = {
        'tasks': request.session['tasks'],
        'task_count': len(request.session['tasks']),
        'theme': get_theme(request),
    }

    return render(request, 'cabinet/tasks.html', context)


def settings_page(request):
    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'change_theme':
            theme = request.POST.get('theme')

            if theme in ['light', 'dark']:
                request.session['theme'] = theme

        elif action == 'delete_name':
            request.session.pop('name', None)

        elif action == 'clear_tasks':
            request.session['tasks'] = []

        elif action == 'delete_cookie':
            request.session['theme'] = 'light'

            response = redirect('settings')
            response.delete_cookie('dark_theme')
            return response

        return redirect('settings')

    context = {
        'name': request.session.get('name', ''),
        'theme': get_theme(request),
        'task_count': len(request.session.get('tasks', [])),
    }

    response = render(request, 'cabinet/settings.html', context)

    if get_theme(request) == 'dark':
        response.set_cookie('dark_theme', 'true')
    else:
        response.delete_cookie('dark_theme')

    return response