# Hybrid-MCA-RISCV (Инструкция для ИИ-агента)

## 1. Цель проекта
Исследовательский Python-пайплайн для научной статьи: **гибридная коррекция аналитической модели `llvm-mca` для RISC-V-ядер при малом числе измерений**.

Вместо предсказания тактов с нуля мы предсказываем **остаточную ошибку (residual)**:
$$\Delta = T_{\text{real}} - T_{\text{mca}}$$

Итоговый прогноз гибридной модели:
$$\hat{T}_{\text{hybrid}} = T_{\text{mca}} + \hat{\Delta}$$

В экспериментах гибридная модель сравнивается с двумя бейзлайнами:
1. Базовая аналитическая модель (`llvm-mca` без коррекции).
2. Чистый ML-бейзлайн (предсказание $T_{\text{real}}$ напрямую по признакам блока без использования `llvm-mca`).

---

## 2. Разделение работы и контракт данных
Замеры реальных тактов ($T_{\text{real}}$) в симуляторе `gem5` выполняет второй участник команды отдельно.

**Зона ответственности этого репозитория:** вся часть на Python (генерация блоков, запуск `llvm-mca`, извлечение признаков, mock-данные для отладки, обучение моделей, метрики, графики). **Код для настройки или запуска `gem5` писать не нужно.**

### Контракт обмена файлами с частью `gem5`
1. **Вход для `gem5`:** папка `data/blocks/`, внутри файлы `<block_id>.s` (например, `alu_001.s`, `mem_015.s`). Каждый файл — чистый базовый блок RISC-V (RV64GC) без меток и переходов (`branch`/`jump`), пригодный для вставки в цикл замера и для скармливания в `llvm-mca`.
2. **Выход из `gem5`:** файл `data/gem5_results.csv` строго с двумя колонками:

```csv
block_id,real_cycles
alu_001,8.12
mem_015,21.45
```

Пока реального файла из `gem5` нет, используется `src/mock_gem5.py` для генерации синтетического `data/gem5_results.csv` в том же формате.

---

## 3. Структура проекта

```text
hybrid-mca-riscv/
├── data/
│   ├── blocks/              # Сгенерированные базовые блоки RISC-V (.s)
│   ├── mca_results.csv      # Выход src/mca_runner.py
│   ├── gem5_results.csv     # Выход gem5 (или заглушки src/mock_gem5.py)
│   └── dataset.csv          # Объединенный датасет (признаки + mca + real + delta)
├── results/
│   ├── models/              # Сохраненные модели (.joblib)
│   └── plots/               # Графики для статьи (.png, 300 dpi)
├── src/
│   ├── __init__.py
│   ├── block_generator.py   # Генерация .s файлов по 5 классам блоков
│   ├── mca_runner.py        # Вызов CLI llvm-mca и парсинг вывода
│   ├── features.py          # Извлечение статических признаков из .s
│   ├── mock_gem5.py         # Генератор заглушки gem5_results.csv для отладки
│   ├── dataset_builder.py   # Склейка features + mca + gem5 в dataset.csv
│   ├── model.py             # Обучение (Ridge, RandomForest, GradientBoosting) + Pure ML
│   └── evaluate.py          # Расчет MAE/MAPE, кривые обучения, графики
├── main.py                  # Единый CLI (argparse) для запуска этапов
├── requirements.txt
└── README.md
```

---

## 4. Требования к модулям

### `src/block_generator.py`
* Генерирует заданное число блоков (по умолчанию 300: по 60 на каждый из 5 классов).
* Классы блоков и префиксы имен файлов:
  1. `alu`: только целочисленная арифметика (`add`, `sub`, `xor`, `and`, `or`, `slli`, `addi`).
  2. `mul_div`: акцент на `mul`, `div`, `rem`.
  3. `memory`: плотные `lw`/`ld` и `sw`/`sd` (использовать базовые регистры `a0`, `a1` со смещениями `0(a0)`, `8(a0)`, `16(a0)` и т.д., чтобы код был безопасен для буфера памяти в `gem5`).
  4. `dep_chain`: длинные цепочки RAW-зависимостей (результат каждой инструкции используется в следующей).
  5. `mixed`: комбинация арифметики, памяти и умножений.
* Длина каждого блока: от 6 до 20 инструкций.
* Использовать только временные регистры `t0`–`t6`, `a2`–`a5` (базовые адреса памяти — строго в `a0`, `a1`).

### `src/mca_runner.py`
* Запускает `llvm-mca -mtriple=riscv64 -mcpu=<cpu> -iterations=100 <file.s>` через `subprocess` (по умолчанию `-mcpu=sifive-u74`).
* Парсит `Total Cycles` (делит на 100 для получения циклов на 1 итерацию -> `mca_cycles`) и `Block RThroughput` (`mca_rthroughput`).
* Сохраняет результат в `data/mca_results.csv` (`block_id,mca_cycles,mca_rthroughput`).
* Если `llvm-mca` не найден в `PATH`, выводит понятную ошибку с подсказкой по установке.

### `src/features.py`
Извлекает из каждого `.s` файла словарь признаков:
* `block_id`, `block_class`
* `n_insts` — общее число инструкций
* `n_alu`, `n_load`, `n_store`, `n_mul_div`, `n_rvc`
* `ratio_mem` = `(n_load + n_store) / n_insts`
* `raw_dep_depth` — максимальная длина цепочки RAW-зависимостей по регистрам внутри блока.

### `src/mock_gem5.py`
* Читает `data/mca_results.csv` и признаки блоков.
* Генерирует правдоподобные синтетические `real_cycles`:
  * На `alu`: `mca_cycles * (1 + шум ±3%)`
  * На `memory`: `mca_cycles + 1.8 * n_load + 1.5 * n_store + шум`
  * На `mul_div`: `mca_cycles + 2.5 * n_mul_div + шум`
  * На `dep_chain`: `mca_cycles + 0.9 * raw_dep_depth + шум`
  * На `mixed`: комбинация поправок по числу соответствующих инструкций + шум
* Сохраняет строго в формате контракта: `data/gem5_results.csv` (`block_id,real_cycles`).

### `src/dataset_builder.py`
* Объединяет признаки из `features.py`, `data/mca_results.csv` и `data/gem5_results.csv` по `block_id`.
* Вычисляет колонку `delta = real_cycles - mca_cycles`.
* Сохраняет итоговую таблицу в `data/dataset.csv`.

### `src/model.py` и `src/evaluate.py`
* Метрики: **MAE** (в тактах) и **MAPE** (в %).
* **Эксперимент 1 (Sample Complexity):** обучение на подвыборках размера $N \in [20, 50, 100, 150, 200, 240]$ с повторением (10 разных `random_state`, расчёт среднего и `std`) на фиксированной отложенной тестовой выборке (20% датасета).
* Сравнить 3 подхода на одном графике (`results/plots/learning_curve.png`):
  1. Голый `llvm-mca` (горизонтальная линия).
  2. Чистый ML (`X -> real_cycles`).
  3. Гибридный корректор (`X -> delta`, затем `mca_cycles + pred_delta`).
* **Эксперимент 2 (Таксономия ошибок по классам):** столбчатая диаграмма MAPE до и после коррекции для каждого из 5 классов (`results/plots/error_by_class.png`).
* **Эксперимент 3 (Важность признаков):** график важности признаков (`results/plots/feature_importance.png`).

---

## 5. Требования к окружению и зависимости

```text
numpy>=1.26
pandas>=2.1
scikit-learn>=1.4
matplotlib>=3.8
seaborn>=0.13
joblib>=1.3
```

---

## 6. Использование (CLI через `main.py`)

```bash
# 1. Сгенерировать базовые блоки всех 5 классов
python main.py generate --count 300 --out data/blocks/

# 2. Прогнать llvm-mca по всем блокам
python main.py mca --blocks data/blocks/ --mcpu sifive-u74 --out data/mca_results.csv

# 3. Сгенерировать mock-данные gem5 (пока нет реального файла)
python main.py mock-gem5 --blocks data/blocks/ --mca data/mca_results.csv --out data/gem5_results.csv

# 4. Собрать итоговый датасет
python main.py build-dataset --blocks data/blocks/ --mca data/mca_results.csv --gem5 data/gem5_results.csv --out data/dataset.csv

# 5. Запустить эксперименты и сохранить графики
python main.py experiment --data data/dataset.csv --model ridge
```

---

## 7. Правила написания кода для агента
* **Стек:** Python 3.10+, `numpy`, `pandas`, `scikit-learn`, `matplotlib`, `seaborn`, `joblib`.
* **Стиль:** Пиши простой, прямой и читаемый код без лишних абстракций, сложных паттернов и тяжелых фреймворков.
* **Порядок реализации:** Реализуй и проверяй модули последовательно:
  1. `requirements.txt` и структура папок.
  2. `block_generator.py` + `features.py`.
  3. `mca_runner.py` + `mock_gem5.py` + `dataset_builder.py`.
  4. `model.py` + `evaluate.py` + `main.py`.
* После каждого шага запускай короткую проверку в терминале, чтобы убедиться, что файлы создаются и формат CSV не сломан.