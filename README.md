# Human Trajectory Analysis System

Система анализа траекторий движения людей в помещениях на основе видеопотока, методов компьютерного зрения и web-визуализации.

Проект разработан в рамках выпускной квалификационной работы НИУ ВШЭ и представляет собой программный комплекс для:

* детекции и сопровождения людей,
* построения траекторий движения,
* анализа пространственно-временных паттернов,
* визуализации аналитики,
* мониторинга активности в помещениях.

---

![Python](https://img.shields.io/badge/Python-3.10-blue)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-orange)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![React](https://img.shields.io/badge/React-Frontend-61DAFB)

---

# Основные возможности

## Computer Vision

* Многообъектное сопровождение людей с использованием YOLOv8n
* Построение траекторий движения
* Потоковая обработка видеоданных
* Поддержка RTSP/IP-потоков

## Обработка траекторий

* Стабилизация маршрутов движения
* Подавление шумовых скачков координат
* Объединение разорванных траекторий
* Повышение непрерывности построения траекторий

## Аналитика перемещений

* Heatmap активности
* Loitering detection
* Кластеризация маршрутов
* Анализ типичных путей движения
* Пространственно-временная аналитика

## Backend & Frontend

* REST API на FastAPI
* Web-интерфейс на React
* JSON export аналитики
* Визуализация маршрутов и событий

---

# Архитектура системы

```text
Видеопоток
    ↓
CV Pipeline
 ├── VideoReader
 ├── Preprocessing
 ├── YOLOv8n Detection
 ├── Multi-Object Tracking
 ├── Trajectory Builder
 └── TrajectoryPostprocessor
    ↓
Behavior Analytics
 ├── Heatmaps
 ├── Loitering Detection
 └── Route Clustering
    ↓
FastAPI Backend
    ↓
React Frontend
```

---

# Ключевая особенность проекта

## TrajectoryPostprocessor

Одной из основных инженерных частей проекта является модуль постобработки траекторий `TrajectoryPostprocessor`.

Модуль предназначен для повышения устойчивости сопровождения объектов и уменьшения ошибок tracking pipeline:

* fragmentation trajectories,
* jitter координат,
* кратковременной потери объектов,
* ложных межкадровых скачков.

Постобработка включает:

* trajectory smoothing,
* abnormal jump suppression,
* trajectory fragment merging.

Это позволяет улучшить качество downstream analytics и повысить непрерывность маршрутов движения.

---

# Результаты постобработки

| Метрика                   | YOLOv8n + Bot-SORT | YOLOv8n + Bot-SORT + postprocessing |
| ------------------------- | ------------------ | ----------------------------------- |
| Средняя ошибка траектории | 14.8 px            | 6.7 px                              |
| Fragmented trajectories   | 24                 | 9                                   |
| Continuous trajectories   | 0.68               | 0.87                                |

---

# Примеры визуализации

---

## Карта активности

![heatmap](screenshots/heatmap.png)

---

## Событие длительного пребывания

![loitering](screenshots/loitering.png)

---

## Траектории движения и кластеризация маршрутов

![clusters](screenshots/clustering.png)

---

# Структура проекта

```text
trajectory-analysis-system/
│
├── cv/
│   ├── analytics/
│   ├── detection/
│   ├── trajectories/
│   ├── custom_io/
│   ├── utils/
│   ├── data/
│   └── main.py
│
├── backend/
│
├── frontend/
│
├── docs/
│   ├── screenshots/
│   ├── diagrams/
│   └── demo/
│
├── output_json/
└── README.md
```

---

# CV Pipeline

CV-модуль отвечает за:

* обработку видеопотока,
* детекцию людей,
* построение траекторий,
* стабилизацию tracking results,
* анализ перемещений.

Основные этапы обработки:

```text
VideoReader
    ↓
Preprocessing
    ↓
YOLOv8n + Tracking
    ↓
Trajectory Builder
    ↓
TrajectoryPostprocessor
    ↓
Behavior Analytics
```

---

# Аналитика перемещений

## Heatmap активности

Отображение распределения активности людей внутри сцены.

## Loitering Detection

Обнаружение объектов, длительное время находящихся в ограниченной области.

## Route Clustering

Выделение типичных маршрутов движения с использованием DBSCAN.

---

# Backend

Backend реализован на FastAPI и обеспечивает:

* REST API,
* сериализацию аналитики,
* передачу данных между подсистемами,
* интеграцию CV pipeline и frontend.

---

# Frontend

Frontend реализован на React и предназначен для:

* визуализации маршрутов,
* отображения heatmap,
* просмотра аналитики,
* мониторинга перемещений через web-интерфейс.

---

# Быстрый запуск

## 1. Клонирование репозитория

```bash
git clone https://github.com/Dilara0880/Indoor-Human-Trajectory-Analysis-System-Based-on-Video-Stream-Processing.git
cd Indoor-Human-Trajectory-Analysis-System-Based-on-Video-Stream-Processing
```

## 2. Установка зависимостей

### CV Module

```bash
pip install -r requirements.txt
```

### Frontend

```bash
npm install
```

## 3. Запуск CV pipeline

```bash
python -m cv.main
```

## 4. Запуск backend

```bash
uvicorn app.main:app --reload
```


## 5. Запуск frontend

```bash
npm run dev
```

# Используемые технологии

## Computer Vision

* OpenCV
* Ultralytics YOLOv8
* NumPy
* Scikit-learn

## Backend

* FastAPI
* REST API

## Frontend

* React
* TypeScript


# Формат экспортируемых данных

Результаты обработки сохраняются в JSON.

Экспортируются:

* trajectories,
* events,
* clusters,
* heatmaps.

Пример структуры:

```json
{
    "track_id": 12,
    "trajectory": [
        {
            "x": 315,
            "y": 220,
            "t": 4.73
        }
    ]
}
```

---

# Практическое применение

Система может использоваться для:

* интеллектуального видеонаблюдения,
* анализа потоков посетителей,
* мониторинга общественных пространств,
* исследования маршрутов движения,
* анализа загруженности зон,
* обнаружения аномального поведения.

---

# Авторы

### Дилара Оразметова

* CV pipeline
* trajectory analytics
* trajectory postprocessing
* behavioral analytics

### Ярослав Старостин

* backend
* frontend
* API
* visualization

