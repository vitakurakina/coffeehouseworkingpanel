let html5QrCode;

function MakeAnOrder() {
    $('#qr-modal').fadeIn(200);
    html5QrCode = new Html5Qrcode("reader");
    
    const qrCodeSuccessCallback = (decodedText, decodedResult) => {
        console.log(`Scan result: ${decodedText}`);
        if (navigator.vibrate) navigator.vibrate(100);
        
        stopScanner();
        // ВАЖНО: Вызываем обработку токена сразу после сканирования
        handleScannedToken(decodedText);
    };

    const config = { fps: 10, qrbox: { width: 250, height: 250 } };
    html5QrCode.start({ facingMode: "environment" }, config, qrCodeSuccessCallback)
        .catch(err => alert("Ошибка камеры: " + err));
}

function stopScanner() {
    if (html5QrCode && html5QrCode.isScanning) {
        html5QrCode.stop().then(() => {
            console.log("Сканер остановлен.");
        }).catch(err => console.error("Ошибка остановки:", err));
    }
}

function closeQRModal() {
    stopScanner();
    $('#qr-modal').fadeOut(200);
    $('#result-display').hide();
}

let currentOrderTotal = 0;

// Выбор товара и подсчет суммы прямо в интерфейсе
function toggleOrderItem(el) {
    let checkbox = $(el).find('.order-check');
    // Чтобы клик по строке не двоил клик по чекбоксу
    if (event.target.type !== 'checkbox') {
        checkbox.prop('checked', !checkbox.prop('checked'));
    }
    calculateOrderTotal();
}

function calculateOrderTotal() {
    let total = 0;
    let selectedItems = [];

    $('.order-check:checked').each(function() {
        let price = parseFloat($(this).data('price'));
        let name = $(this).data('name');
        
        total += price;
        selectedItems.push(name);
    });

    currentOrderTotal = total;
    $('#order-total').text(total);
    return { total, items: selectedItems };
}

// Переход к оплате
function startPayment() {
    if (currentOrderTotal === 0) {
        alert("Выберите хотя бы один товар!");
        return;
    }
    // Открываем модалку со сканером
    MakeAnOrder();
}

// Функция для извлечения CSRF токена из куки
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

function handleScannedToken(token) {
    const order = calculateOrderTotal();
    const csrftoken = getCookie('csrftoken'); // Получаем токен

    $.get('/api/get_client/', { token: token }, function(data) {
        if (data.status === 'success') {
            
            $.ajax({
                url: '/api/complete_order/',
                method: 'POST',
                data: {
                    'token': token,
                    'total_sum': order.total
                },
                headers: { 'X-CSRFToken': csrftoken }, // Передаем токен в заголовке
                success: function(response) {
                    if (response.status === 'success') {
                        closeQRModal();
                        alert(`Заказ оплачен!\nНачислено бонусов: ${response.added}\nНовый баланс: ${response.new_balance}`);
                        resetOrder();
                    }
                },
                error: function(xhr) {
                    alert("Ошибка при выполнении заказа: " + xhr.status);
                }
            });

        } else {
            alert("Ошибка: " + data.message);
        }
    });
}

function resetOrder() {
    $('.order-check').prop('checked', false);
    calculateOrderTotal();
}

// Функции сканера остаются прежними (MakeAnOrder, stopScanner, closeQRModal)