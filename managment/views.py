from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.db.models import F
import math
# Добавлены DrinksPrices и DrinksSizes для работы с ценами и объемами
from .models import Workers, Desserts, Ingredients, IngredientsCategories, Drinks, Users, DrinksPrices, DrinksSizes

def worker_panel(request, tab_name=None):
    if 'worker_id' not in request.session:
        return redirect('login')

    # Обработка переключения статусов (складская логика)
    if request.method == "POST":
        item_id = request.POST.get('item_id')
        item_type = request.POST.get('type')
        action = request.POST.get('action')
        
        new_status = True if action == 'on' else False

        if item_type == 'dessert':
            item = Desserts.objects.get(id_dessert=item_id)
            item.is_avalaible = new_status
            item.save()
        elif item_type == 'ingredient':
            item = Ingredients.objects.get(id_ingridient=item_id)
            item.in_stock = new_status
            item.save()
        elif item_type == 'drink':
            item = Drinks.objects.get(id_drink=item_id)
            item.is_avalaible = new_status
            item.save()

    # Сбор данных для вкладок
    desserts = Desserts.objects.all()
    categories = IngredientsCategories.objects.prefetch_related('ingredients').all().order_by('name')
    drinks = Drinks.objects.all().order_by('name')

    # ПОДГОТОВКА ДАННЫХ ДЛЯ КАССЫ (Ordering)
    # Используем select_related для id_drink и id_size, чтобы получить названия за один запрос
    pricing_data = DrinksPrices.objects.select_related('id_drink', 'id_size').all().order_by('id_drink__name')

    return render(request, 'managment/panel.html', {
        'desserts': desserts,
        'categories': categories,
        'drinks': drinks,
        'pricing_data': pricing_data,  # Эти данные пойдут в секцию Ordering
        'active_tab': tab_name,
    })

def login_view(request):
    if request.method == "POST":
        l = request.POST.get('login')
        p = request.POST.get('password')
        try:
            worker = Workers.objects.get(login=l, password_hash=p)
            request.session['worker_id'] = worker.id_worker
            return redirect('panel')
        except Workers.DoesNotExist:
            return render(request, 'managment/login.html', {'error': 'Ошибка входа'})
    return render(request, 'managment/login.html')

def logout_view(request):
    if 'worker_id' in request.session:
        del request.session['worker_id']
    return redirect('login')

def get_client_info(request):
    token = request.GET.get('token')
    try:
        user = Users.objects.get(qr_token=token)
        return JsonResponse({
            'status': 'success',
            'login': user.login,
            'points': user.bonus_amount
        })
    except Users.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Пользователь не найден'})

def complete_order(request):
    if request.method == "POST":
        token = request.POST.get('token')
        total_sum = float(request.POST.get('total_sum', 0))
        
        # Рассчитываем 10% и округляем до целого (int)
        bonuses_to_add = math.floor(total_sum * 0.1)
        
        try:
            # Ищем пользователя и атомарно обновляем баланс
            user = Users.objects.get(qr_token=token)
            user.bonus_amount = F('bonus_amount') + bonuses_to_add
            user.save()
            
            # Обновляем объект в памяти для ответа
            user.refresh_from_db()
            
            return JsonResponse({
                'status': 'success',
                'added': bonuses_to_add,
                'new_balance': user.bonus_amount
            })
        except Users.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Пользователь не найден'})
    return JsonResponse({'status': 'error', 'message': 'Invalid request'})