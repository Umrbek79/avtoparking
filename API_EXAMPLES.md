# Примеры использования API выезда автомобилей

## Предварительные требования

1. Авторизация в системе
2. Наличие автомобиля на штрафплощадке
3. Настроенный тариф

## Примеры запросов

### 1. Проверка готовности автомобиля к выезду

```bash
# Получить статус готовности автомобиля к выезду
curl -X GET "http://localhost:8000/api/avto-exit-status/1/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json"
```

**Ответ:**
```json
{
    "avto_id": 1,
    "nomer": "01A777BB",
    "tip_nomi": "Легковой",
    "modelavto_nomi": "Nexia",
    "sana": "2024-01-15T10:30:00Z",
    "days": 5,
    "tarif": 50000.0,
    "total_summa": 250000.0,
    "total_oplata": 200000.0,
    "ostatok": 50000.0,
    "can_exit": false,
    "oplata_history": [
        {
            "id": 1,
            "sana": "2024-01-16T10:30:00Z",
            "summa": 100000.0,
            "primech": "Первая оплата"
        },
        {
            "id": 2,
            "sana": "2024-01-18T15:45:00Z",
            "summa": 100000.0,
            "primech": "Вторая оплата"
        }
    ]
}
```

### 2. Регистрация выезда автомобиля

```bash
# Зарегистрировать выезд автомобиля
curl -X POST "http://localhost:8000/api/exit-avto/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "avto_id": 1,
    "ruxsat_fio": "Иванов И.И.",
    "primech": "Полная оплата произведена"
  }'
```

**Успешный ответ:**
```json
{
    "id": 1,
    "avto_id": 1,
    "nomer": "01A777BB",
    "chiqish": "2024-01-20T15:45:00Z",
    "total_summa": 250000.0,
    "total_oplata": 250000.0,
    "ostatok": 0.0,
    "days": 5,
    "ruxsat_fio": "Иванов И.И.",
    "primech": "Полная оплата произведена"
}
```

**Ответ при неполной оплате:**
```json
{
    "detail": "Avto not fully paid",
    "total_summa": 250000.0,
    "total_oplata": 200000.0,
    "ostatok": 50000.0,
    "days": 5,
    "tarif": 50000.0
}
```

### 3. Получение истории вышедших автомобилей

```bash
# Получить историю вышедших автомобилей за период
curl -X GET "http://localhost:8000/api/my-exited-avtos/?start=2024-01-01&end=2024-01-31" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json"
```

**Ответ:**
```json
[
    {
        "id": 1,
        "nomer": "01A777BB",
        "tip_nomi": "Легковой",
        "modelavto_nomi": "Nexia",
        "sana": "2024-01-15T10:30:00Z",
        "chiqish": "2024-01-20T15:45:00Z",
        "tarif": 50000.0,
        "days": 5,
        "total_summa": 250000.0,
        "total_oplata": 250000.0,
        "ostatok": 0.0,
        "ruxsat_fio": "Иванов И.И.",
        "primech": "Полная оплата произведена"
    }
]
```

### 4. Получение истории разрешений на выезд

```bash
# Получить историю разрешений на выезд
curl -X GET "http://localhost:8000/api/ruxsat-history/?start=2024-01-01&end=2024-01-31" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json"
```

**Ответ:**
```json
[
    {
        "id": 1,
        "avto_id": 1,
        "nomer": "01A777BB",
        "tip_nomi": "Легковой",
        "modelavto_nomi": "Nexia",
        "sana_ruxsat": "2024-01-20T10:30:00Z",
        "sana_chiqish": "2024-01-20T15:45:00Z",
        "ruxsat_fio": "Иванов И.И.",
        "days": 5,
        "total_summa": 250000.0,
        "primech": "Полная оплата произведена"
    }
]
```

## JavaScript примеры

### Проверка готовности к выезду

```javascript
async function checkExitStatus(avtoId) {
    try {
        const response = await fetch(`/api/avto-exit-status/${avtoId}/`, {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.can_exit) {
            console.log('Автомобиль готов к выезду');
            return data;
        } else {
            console.log(`Остаток к оплате: ${data.ostatok} сум`);
            return data;
        }
    } catch (error) {
        console.error('Ошибка при проверке статуса:', error);
    }
}
```

### Регистрация выезда

```javascript
async function registerExit(avtoId, ruxsatFio, primech) {
    try {
        const response = await fetch('/api/exit-avto/', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                avto_id: avtoId,
                ruxsat_fio: ruxsatFio,
                primech: primech
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            console.log('Выезд успешно зарегистрирован:', data);
            return data;
        } else {
            const error = await response.json();
            console.error('Ошибка при регистрации выезда:', error);
            return error;
        }
    } catch (error) {
        console.error('Ошибка при регистрации выезда:', error);
    }
}
```

### Получение истории выездов

```javascript
async function getExitHistory(startDate, endDate) {
    try {
        const params = new URLSearchParams();
        if (startDate) params.append('start', startDate);
        if (endDate) params.append('end', endDate);
        
        const response = await fetch(`/api/my-exited-avtos/?${params}`, {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        console.log('История выездов:', data);
        return data;
    } catch (error) {
        console.error('Ошибка при получении истории:', error);
    }
}
```

## Python примеры

### Проверка готовности к выезду

```python
import requests

def check_exit_status(avto_id, token):
    url = f"http://localhost:8000/api/avto-exit-status/{avto_id}/"
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        data = response.json()
        if data['can_exit']:
            print(f"Автомобиль {data['nomer']} готов к выезду")
        else:
            print(f"Остаток к оплате: {data['ostatok']} сум")
        return data
    else:
        print(f"Ошибка: {response.status_code}")
        return None
```

### Регистрация выезда

```python
def register_exit(avto_id, ruxsat_fio, primech, token):
    url = "http://localhost:8000/api/exit-avto/"
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }
    data = {
        'avto_id': avto_id,
        'ruxsat_fio': ruxsat_fio,
        'primech': primech
    }
    
    response = requests.post(url, headers=headers, json=data)
    
    if response.status_code == 201:
        result = response.json()
        print(f"Выезд зарегистрирован: {result['nomer']}")
        return result
    else:
        error = response.json()
        print(f"Ошибка: {error}")
        return error
```

## Обработка ошибок

### Основные коды ошибок:

- **400 Bad Request** - Неверные данные запроса
- **403 Forbidden** - Нет прав доступа
- **404 Not Found** - Автомобиль не найден
- **400 Avto already exited** - Автомобиль уже выехал
- **400 Avto not fully paid** - Неполная оплата

### Пример обработки ошибок:

```javascript
async function handleExitRequest(avtoId, ruxsatFio, primech) {
    try {
        const response = await registerExit(avtoId, ruxsatFio, primech);
        
        if (response.detail === 'Avto not fully paid') {
            alert(`Неполная оплата. Остаток: ${response.ostatok} сум`);
            return false;
        } else if (response.detail === 'Avto already exited') {
            alert('Автомобиль уже выехал');
            return false;
        } else if (response.detail === 'Avto not found') {
            alert('Автомобиль не найден');
            return false;
        }
        
        return true;
    } catch (error) {
        console.error('Ошибка:', error);
        return false;
    }
}
``` 