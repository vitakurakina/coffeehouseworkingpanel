// Функция сворачивания/разворачивания категорий
function toggleCategory(header) {
    const content = header.nextElementSibling;
    header.classList.toggle('closed');
    $(content).slideToggle(300);
}

// Переключение вкладок (Ингредиенты / Десерты / Напитки)
function openTab(evt, tabName) {
    $('.tab-content').removeClass('active');
    $('.menu-btn').removeClass('active');
    $('#' + tabName).addClass('active');
    $(evt.currentTarget).addClass('active');
    history.pushState({ tab: tabName }, "", "/" + tabName);
}

// Модальное окно
function addDrink() {
    $('#drinkModal').fadeIn(200);
}

function closeModal() {
    $('#drinkModal').fadeOut(200);
}

// Часы в хедере
function updateClock() {
    const now = new Date();
    const timeStr = now.toLocaleTimeString('ru-RU', { hour12: false });
    const timeElement = document.getElementById('current-time');
    if (timeElement) {
        timeElement.textContent = timeStr;
    }
}

// Получение CSRF токена
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Основной блок после загрузки страницы
$(document).ready(function() {


    function switchTab(tabName, updateHistory = true) {
        // Скрываем все вкладки и убираем активные классы с кнопок
        $('.tab-content').removeClass('active');
        $('.menu-btn').removeClass('active');

        // Показываем нужную вкладку и подсвечиваем кнопку
        $('#' + tabName).addClass('active');
        $(`.menu-btn[data-tab="${tabName}"]`).addClass('active');

        // Обновляем URL в строке браузера
        if (updateHistory) {
            const newUrl = `/panel/${tabName}/`;
            window.history.pushState({ tab: tabName }, '', newUrl);
        }
    }

    // Обработчик клика по меню
    $('.menu-btn').on('click', function(e) {
        e.preventDefault(); // Запрещаем стандартный переход по ссылке
        const tabName = $(this).data('tab');
        switchTab(tabName);
    });

    // Логика при загрузке страницы: проверяем URL
    const pathParts = window.location.pathname.split('/').filter(p => p); 
    const lastPart = pathParts[pathParts.length - 1];
    const validTabs = ['ingredients', 'desserts', 'drinks'];

    if (validTabs.includes(lastPart)) {
        switchTab(lastPart, false);
    }

    // Обработка кнопки "Назад" в браузере
    window.onpopstate = function(event) {
        if (event.state && event.state.tab) {
            switchTab(event.state.tab, false);
        }
    };
    // 1. Инициализация часов
    setInterval(updateClock, 1000);
    updateClock();

    // 2. Скрываем категории по умолчанию
    $('.category-content').hide(); 
    $('.category-header').addClass('closed');

    // 3. Обработка переключателей (Делегирование события для новых элементов)
    $(document).on('change', '.toggle-check', function() {
        const $checkbox = $(this);
        const itemId = $checkbox.data('id');
        const itemType = $checkbox.data('type');
        const isChecked = $checkbox.is(':checked');

        $checkbox.closest('.card').css('opacity', '0.5');

        $.ajax({
            url: window.location.href,
            method: 'POST',
            data: {
                'item_id': itemId,
                'type': itemType,
                'action': isChecked ? 'on' : 'off',
                'csrfmiddlewaretoken': getCookie('csrftoken')
            },
            success: function(response) {
                $checkbox.closest('.card').css('opacity', '1');
                console.log(itemType + " ID:" + itemId + " обновлен");
            },
            error: function() {
                alert("Ошибка при сохранении!");
                $checkbox.prop('checked', !isChecked);
                $checkbox.closest('.card').css('opacity', '1');
            }
        });
    });

    // 4. Создание нового напитка
    $('#addDrinkForm').on('submit', function(e) {
        e.preventDefault();
        const drinkName = $(this).find('input[name="name"]').val();

        $.ajax({
            url: window.location.href,
            method: 'POST',
            data: {
                'action': 'create_drink',
                'name': drinkName,
                'csrfmiddlewaretoken': getCookie('csrftoken')
            },
            success: function(response) {
                // response.id должен прийти из Django views.py
                const newCard = `
                    <div class="card">
                        <label class="switch">
                            <input type="checkbox" class="toggle-check" 
                                   data-id="${response.id}" 
                                   data-type="drink" checked>
                            <span class="slider"></span>
                        </label>
                        <span class="item-name">${drinkName}</span>
                    </div>`;
                
                // Добавляем в сетку (проверьте селектор, в HTML он может быть #drinks-list)
                const container = $('#drinks-list').length ? $('#drinks-list') : $('#drinks .ingredients-grid');
                container.append(newCard);
                
                closeModal();
                $('#addDrinkForm')[0].reset();
            },
            error: function() {
                alert('Ошибка при создании напитка');
            }
        });
    });
});






function openEditModal(card) {
    const $card = $(card);
    
    // Заполняем поля данными из атрибутов карточки
    $('#edit-id').val($card.data('id'));
    $('#edit-title').text('Напиток: ' + $card.data('name'));
    $('#edit-price').val($card.data('price'));
    $('#edit-description').val($card.data('description'));
    $('#edit-ingredients-list').text($card.data('ingredients') || 'Ингредиенты не указаны');
    
    $('#editDrinkModal').fadeIn(200);
}

function closeEditModal() {
    $('#editDrinkModal').fadeOut(200);
}

// Обработка сохранения
$(document).ready(function() {
    $('#editDrinkForm').on('submit', function(e) {
        e.preventDefault();
        
        const formData = {
            'action': 'update_drink_details',
            'drink_id': $('#edit-id').val(),
            'price': $('#edit-price').val(),
            'description': $('#edit-description').val(),
            'csrfmiddlewaretoken': getCookie('csrftoken')
        };

        $.ajax({
            url: window.location.href,
            method: 'POST',
            data: formData,
            success: function(response) {
                // Обновляем данные на самой карточке, чтобы при следующем открытии они были актуальны
                const $card = $(`.drink-card[data-id="${formData.drink_id}"]`);
                $card.data('price', formData.price);
                $card.data('description', formData.description);
                
                alert('Данные обновлены!');
                closeEditModal();
            },
            error: function() {
                alert('Ошибка при сохранении данных');
            }
        });
    });
});