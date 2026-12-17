# Финальный проект: аудит процесса управления ИТ-инцидентами (ServiceNow ITSM)

**Команда:** Пасюков М.О., Цыбин Д.Э., Корелов А.С.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/drive/1fiyLrpxkcjJx9EjG4vXdJvDhkli9g_Un?usp=sharing)

**Выполненный ноутбук в Google Colab:** https://colab.research.google.com/drive/1fiyLrpxkcjJx9EjG4vXdJvDhkli9g_Un?usp=sharing

## 1. Объект и данные
* **Процесс:** управление ИТ-инцидентами (регистрация, приоритизация, маршрутизация, решение, закрытие; ориентиры — практики ITIL, ГОСТ Р 57580).
* **Данные:** открытый обезличенный журнал событий *UCI ServiceNow: Incident Management Process Enriched Event Log* (`141 712` событий по `24 918` уникальным инцидентам, `36` полей, лицензия `CC BY 4.0`, https://archive.ics.uci.edu/dataset/498/incident+management+process+enriched+event+log).

---

## 2. Состав файлов

| Файл | Назначение |
|---|---|
| [ITSM_Audit_Mini_Project.ipynb](ITSM_Audit_Mini_Project.ipynb) | Основной ноутбук с расчётами, выводами и графиками |
| [artifacts/audit_report_verified.md](artifacts/audit_report_verified.md) | Итоговый отчёт со ссылками `[S1]..[S14]`, программой аудита и ограничениями |
| [artifacts/data_passport.csv](artifacts/data_passport.csv) | Паспорт приёмки выгрузки (13 проверок) |
| [artifacts/drift_report.csv](artifacts/drift_report.csv) | Общий и сегментный `PSI` по группам поддержки |
| [artifacts/anomaly_queue_top200.csv](artifacts/anomaly_queue_top200.csv) | Очередь из 200 инцидентов мая с причинами срабатывания |
| [artifacts/jev_triage_results.csv](artifacts/jev_triage_results.csv) | Сверка правил и модели решений `jev-1.14` (`N = 40`) |
| [artifacts/jev_triage_cache.json](artifacts/jev_triage_cache.json) | Сохранённые ответы `jev-1.14` |
| [artifacts/deepseek_summary_cache.json](artifacts/deepseek_summary_cache.json) | Сохранённое резюме `deepseek-v4.1-flash` по словарю `SRC` |
| [artifacts/group_concentration_audit_plan.csv](artifacts/group_concentration_audit_plan.csv) | Показатели групп поддержки, `HHI` и отбор в план по `EV/c` |
| [artifacts/project_metrics.json](artifacts/project_metrics.json) | Сводка расчётных метрик |
| `figures/fig1..fig8.png` | Графики к разделам ноутбука |

---

## 3. Основные результаты по этапам анализа

| Этап | Артефакт | Ключевые показатели | Вывод |
|---|---|---|---|
| Приёмка данных | `artifacts/data_passport.csv` | `141 712` событий, `24 918` инцидентов; без `cmdb_ci` — `99,8%`; `resolved_at` в первой строке — `91,9%`; после `31.05.2016` — `274` инц. (пропуск `99,7%` номеров) → когорта `24 638` инц. | Выгрузка принята с карантином пост-майского хвоста и исключением полей шапки из входных признаков `T+0` |
| Стабильность и дрейф | `artifacts/drift_report.csv` | Срыв SLA март vs май: `60,1%` vs `22,5%`; общий `PSI` март→апр `0,365`, апр→май `0,009`; сегментный `PSI` в мае: `Group 23` `0,724`, `Group 24` `0,445`, `Group 39` `0,288` | Общий поток с апреля стабилен, внутри отдельных групп поддержки выявлен скрытый сдвиг |
| Процесс и риски | Реестр рисков в ноутбуке | 5 этапов (`New → Приоритизация → Маршрутизация → Resolved → Closed`), 6 рисков (`Р-01..Р-06`), автозакрытие ~`120 ч` у `86,0%` заявок | Риски сопоставлены с этапами процесса и проверочными индикаторами |
| Правила и очередь аномалий | `artifacts/anomaly_queue_top200.csv` | Гипотеза `Awaiting User Info` не подтвердилась (`2,98%` vs `3,41%`); `R1`: `118` → `0`; `R5a` (`316`, срыв `2,2%`) vs `R5b` (`31`, срыв `48,4%`); гибрид `P@100 = 0,870` (`Lift@100 = 3,87x`) | Разделены звонки 1-й линии без даты решения и обходы контроля закрытия; сформирована приоритизированная очередь |
| Каскадный триаж | `artifacts/jev_triage_results.csv` | Выборка `N = 40`: совпадение с правилами `67,5%` (95% ДИ Уилсона `52,0–79,9%`), каппа Коэна `0,581` | Модель решений `jev-1.14` отделяет затяжные операционные сбои (`made_sla = False`) от пограничных карточек для ручной проверки |
| Концентрация и план проверки | `artifacts/group_concentration_audit_plan.csv` | Лидер `Group 70` (`41,6%`, `HHI = 1882,1 > 1800`); бюджет `35` дн. (`EV/день`): `5` групп (`34,1` дн.), `EV 3 716` vs `3 656` (`P1–P2: 247 vs 204`) | Выявлена высокая концентрация нагрузки; отбор по `EV/день` даёт больший охват критичных заявок |
| Валидация модели `T+0` | Таблица валидации в ноутбуке | Логрегрессия (апр→май): `ROC-AUC = 0,758` (`95%` ДИ `0,743–0,771`), `PR-AUC = 0,495`, `Lift@10% = 2,64x`, `ECE = 0,0305` (было `0,1025`), `HGB = 0,649`, `DIR = 0,905`, `|EOD| = 0,004` | Допуск с ограничениями при обучении на штатном окне и контроле `PSI`; тест с полями шапки подтвердил риск утечки (`0,938`) |
| Программа аудита и отчёт | `artifacts/audit_report_verified.md` | `6` процедур (`П-01..П-06`), `14/14` утверждений `[S1..S14]` сверены кодом, `5` ограничений, резюме `deepseek-v4.1-flash` | Программа аудита сформирована по выявленным зонам риска, все показатели проверены программно |

---

## 4. Запуск
* При отсутствии локального CSV ноутбук автоматически скачивает архив датасета из репозитория UCI (`SEED = 42`).
* Для живого вызова `jev-1.14` и `deepseek-v4.1-flash` используется ключ `OPENCODE_API_KEY` (в секретах Google Colab или в локальном `.env`). При запуске без ключа автоматически используются сохранённые ответы из `artifacts/jev_triage_cache.json` и `artifacts/deepseek_summary_cache.json`.
