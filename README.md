# WEBCam PC Controller

Управление мышью жестами рук через веб-камеру (Windows, Python, MediaPipe).

## Жесты

| Рука   | Жест                     | Действие                                   |
|--------|--------------------------|--------------------------------------------|
| Правая | указательный палец       | курсор                                     |
| Левая  | большой + указательный   | ЛКМ (держать - зажата, вместе с движением правой - перетаскивание) |
| Левая  | указательный + средний   | ПКМ                                        |

Клавиши в окне превью: **Пробел** - пауза, **Q / Esc** - выход.

## Установка и запуск

Нужен Python 3.10+ и Windows.

```
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Модель распознавания рук (~7 МБ) скачается автоматически при первом запуске в папку `models/`.

## Настройка

Все параметры - в [`gesture_control/config.py`](gesture_control/config.py):
пороги касания пальцев (`LMB_ON/OFF`, `RMB_ON/OFF`), сглаживание курсора,
какая рука водит курсор (`CURSOR_HAND`, `SWAP_HANDS`) и т.д.
Текущие значения касаний видны на полосках `L` / `R` внизу окна превью.

## Структура

```
main.py                        точка входа
gesture_control/
  app.py                       главный цикл
  config.py                    настройки
  camera.py                    захват кадров
  hand_tracker.py              распознавание рук (MediaPipe)
  hand_roles.py                какая рука - курсор, какая - клики
  gestures.py                  распознавание касаний пальцев
  cursor_controller.py         движение курсора
  click_controller.py          ЛКМ / ПКМ
  mouse_button.py              логика одной кнопки (клик, зажатие, антиспам)
  mouse.py                     управление мышью через WinAPI
  filters.py                   сглаживание (One Euro filter)
  overlay.py                   окно превью
  landmarks.py                 номера точек руки
```
