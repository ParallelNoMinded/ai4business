## Изменения после [комментариев преподавателя](./REVIEW.md):
1) Добавлено:
- практикум 1 задание 1: изменен порог в 1% для предоставления разных выходных данных блокера при границах 0,3% и 3%.\
  Файл: P1_data_readiness_colab_HW_ready_v2.ipynb
- практикум 2 задание 4: изменено описание выводов в части указания, что пересчет идет по тем же данным, что и признаки. Внешние данные не подгружались (отсутствовала независимость).\
  Файл: P2_anomalies_colab_HW_ready_v2.ipynb
2) Добавлена таблица с результатами (здесь ниже по тексту).

## Общие сведения

**Домашнее задание выполнено группой:** Самарин И., Раевская К., Федотов Д.

**Вклад каждого** определен с учетом и технических знаний и текущего профиля\ специализации в работе:

- техническая часть - **Самарин И.**,
- и больше внутренняя задача, чем непосредственно для рамок обучения: «перевод» полученного технического материала в аудиторскую составляющую и возможности потенциального применения именно для нашего направления - **Раевская К., Федотов Д.**

**Исходные данные не менялись.** Сценарии из заданий не наш профиль, поэтому разбирать эти данные или создавать новые – равнозначная задача для нас, собственных аналогичных данных нет.

**Главная цель для нас** - понять подход и варианты, которые в принципе могут быть использованы в работе. Исходные данные с к этой задаче вполне подходят.

Работали с применением **вайбкодинга**, при этом не просто решали задачу, а все таки делали запрос на пояснение и раскрытие происходящего в коде и что, с точки зрения аудита там смотрится, покрываемый риск, какие пороги и почему, как интерпретировать результат.

## Итоги выполнения заданий

| Задание | Результат | Файл |
|---|---|---|
| <b style="font-size:1.4em">Практикум 1</b> |
| 1. Подберите порог блокера для разрывов нумерации так, чтобы гейт различал «потеряно 0,3%» и «потеряно 0,03%» — проверьте на двух значениях | ✅&nbsp;Выполнено | [Файл&nbsp;1](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P1_homework/P1_data_readiness_colab_HW_ready_v2.ipynb) |
| 2. Добавьте проверку «круглые суммы» в `passport()` и решите: блокер или внимание | ✅&nbsp;Выполнено | [Файл 1](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P1_homework/P1_data_readiness_colab_HW_ready_v2.ipynb) |
| 3. Внесите дрейф в один счёт Q2 и найдите его в `seg` | ✅ Выполнено | [Файл 1](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P1_homework/P1_data_readiness_colab_HW_ready_v2.ipynb) |
| 4. Сравните P@k при k=50/200/500 и выберите k под ёмкость проверки 100 проводок в неделю | ✅ Выполнено | [Файл 1](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P1_homework/P1_data_readiness_colab_HW_ready_v2.ipynb) |
| 5. Найдите в Loghub три самых редких шаблона и объясните, что делать с ними аудитору | ✅ Выполнено | [Файл 1](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P1_homework/P1_data_readiness_colab_HW_ready_v2.ipynb) |
| <b style="font-size:1.4em">Практикум 2</b> |  |  |
| 1. Убрать `pair_share` и `user_day_cnt`: как меняется полнота по типам D и E? |  ✅ Выполнено| [Файл 2](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P2_homework/P2_anomalies_colab_HW_ready_v2.ipynb) |
| 2. Подберите вес в `гибрид` (сейчас правила идут строго первыми): сделайте мягкое смешивание и сравните P@200 | ✅ Выполнено | [Файл 2](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P2_homework/P2_anomalies_colab_HW_ready_v2.ipynb) |
| 3. Выберите k под ёмкость 100 проводок в неделю и посчитайте p·V > c для своих V и c | ✅ Выполнено | [Файл 2](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P2_homework/P2_anomalies_colab_HW_ready_v2.ipynb) |
| 4. Проверьте вручную 30 причин срабатывания: в скольких причины подтверждаются данными алерта? | ✅ Выполнено | [Файл 2](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P2_homework/P2_anomalies_colab_HW_ready_v2.ipynb) |
| 5. Найдите в Loghub две самые необычные сессии и опишите, что проверит аудитор | ✅ Выполнено | [Файл 2](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P2_homework/P2_anomalies_colab_HW_ready_v2.ipynb) |
| <b style="font-size:1.4em">Практикум 3</b> |  |  |
| 1. Уберите `anom_alerts` и `months_since_audit`: как меняются PR-AUC и Lift@10% на всех объектах | ✅ Выполнено | [Файл 3](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P3_homework/P3_audit_planning_colab_HW_ready.ipynb) |
| 2. Обучите модель на **всех** объектах (используя `y_true`) и сравните с обучением на проверенных: насколько велико смещение выборки? | ✅ Выполнено | [Файл 3](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P3_homework/P3_audit_planning_colab_HW_ready.ipynb) |
| 3. Задайте бюджет 1000 и 3000 чел.-дней: как меняется отбор и реализованная ценность? | ✅ Выполнено | [Файл 3](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P3_homework/P3_audit_planning_colab_HW_ready.ipynb) |
| 4. Измените допустимую ошибку TM в МУС с 2% до 1%: во сколько раз растёт выборка? | ✅ Выполнено | [Файл 3](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P3_homework/P3_audit_planning_colab_HW_ready.ipynb) |
| 5. Проверьте 3 строки черновика программы: все ли процедуры есть в библиотеке и сопровождаются источником? | ✅ Выполнено | [Файл 3](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P3_homework/P3_audit_planning_colab_HW_ready.ipynb) |
| <b style="font-size:1.4em">Практикум 4</b> |  |  |
| 1. Замените `fake_llm` на вызов локальной модели и повторите блок 2: сколько ответов отклоняет валидатор? | ✅ Выполнено | [Файл 4](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P4_homework/P4_genai_risk_colab_HW_ready.ipynb) |
| 2. Добавьте в `check` проверку охвата (слова «по подразделению», «по банку») и измерьте полноту по этому типу | ✅ Выполнено | [Файл 4](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P4_homework/P4_genai_risk_colab_HW_ready.ipynb) |
| 3. Выберите размер выборки ручной проверки так, чтобы интервал для доли ошибок 10% был уже 0,10 | ✅ Выполнено | [Файл 4](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P4_homework/P4_genai_risk_colab_HW_ready.ipynb) |
| 4. Добавьте свой сценарий в JSON, пропустите через `validate` и посчитайте VaR99 и ES99 | ✅ Выполнено | [Файл 4](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P4_homework/P4_genai_risk_colab_HW_ready.ipynb) |
| 5. Увеличьте допустимый простой с 4 до 6 часов: как меняется P(простой > порога) по сценариям? | ✅ Выполнено | [Файл 4](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P4_homework/P4_genai_risk_colab_HW_ready.ipynb) |
| <b style="font-size:1.4em">Практикум 5</b> |  |  |
| 1. Измените порог отбора для справедливости (топ-10% → топ-5%) и повторите блок 5: как меняются DIR и EOD? | ✅ Выполнено | [Файл 5](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P5_homework/P5_validation_project_colab_HW_ready.ipynb) |
| 2. Добавьте проверку калибровки по группам (ECE для A и B) в отчёт валидации | ✅ Выполнено | [Файл 5](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P5_homework/P5_validation_project_colab_HW_ready.ipynb) |
| 3. Добавьте в `scan_pickle` свой список запрещённых имён и проверьте на трёх файлах | ✅ Выполнено | [Файл 5](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P5_homework/P5_validation_project_colab_HW_ready.ipynb) |
| 4. В проекте закупок добавьте тест «поставщик без истории + крупная сумма» и измерите precision | ✅ Выполнено | [Файл 5](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P5_homework/P5_validation_project_colab_HW_ready.ipynb) |
| 5. Постройте свой отчёт по шаблону: 5 утверждений, у каждого ссылка на источник, числа проверены кодом | ✅ Выполнено | [Файл 5](https://github.com/ParallelNoMinded/ai4business/edit/main/solutions_final_project/Samarin_Raevskaya_Fedotov/P5_homework/P5_validation_project_colab_HW_ready.ipynb) |
