# Состав DEAD EARTH SRP и кандидаты для Horizon

[Выбор версии и план первого запуска](README.md) · [Что проверено](checks.md)

Основа сравнения — [SRP 1.1.0, b9ee408](https://github.com/Vlashex/HBM-Bunker/tree/b9ee408c9047fab1b49e437254077f8a459e304b). Дополнительные моды In Control! и V0id’s Smart Backpacks из ветки release/srp-1.1.3 в инвентаризацию не входят.

## Что определяет игровой процесс

1. **Ресурсы и производство.** Сито даёт руду, семена и сырьё. Слитки и пыль одного материала приводятся к общей форме. Сталь и пластины требуют металлургии. Железные пластины открывают раннее хранилище и инструменты, стальные пластины и схемы — пресс AE2 и автоматизацию. У EMC есть явный список разрешённого сырья. Автоматический расчёт цены готовых механизмов нарушит баланс. [Прогрессия](https://github.com/Vlashex/HBM-Bunker/blob/b9ee408c9047fab1b49e437254077f8a459e304b/legacy/progression/README.md) · [Материалы](https://github.com/Vlashex/HBM-Bunker/blob/b9ee408c9047fab1b49e437254077f8a459e304b/legacy/materials/README.md)
2. **Кампания.** [Серверный тик](https://github.com/Vlashex/HBM-Bunker/blob/b9ee408c9047fab1b49e437254077f8a459e304b/legacy/coordinator/src/main/java/dev/deadearth/legacy/LegacyRuntime.java#L73) обслуживает мост и сита ещё до проверки онлайна. Без живых игроков выживания останавливаются часы кампании и осада реле. С игроками опыт, броня, убийства, смерти и урон влияют на давление. Первый час действует плавный рост сложности от 0,1 до 1. Каждые 20 активных тиков координатор рассчитывает эволюцию и синхронизирует её с SRP. При 20 TPS каждая фаза погоды длится два часа. Затишье даёт ×1, жара ×0,5, пепельная зима ×1,8. [Коэффициенты](https://github.com/Vlashex/HBM-Bunker/blob/b9ee408c9047fab1b49e437254077f8a459e304b/legacy/pack/config/dead-earth/coordinator.json)
3. **Бункер и осада.** Стартовая защита длится 216 000 активных тиков. Реле удерживает 3×3 чанка, до шести зон. Сканер учитывает физические запасы, ME-ячейки и состояние турелей. Неоткрытый лут не создаётся. Эти показатели идут в [контекст событий](https://github.com/Vlashex/HBM-Bunker/blob/b9ee408c9047fab1b49e437254077f8a459e304b/legacy/coordinator/src/main/java/dev/deadearth/legacy/LegacyRuntime.java#L244). Формула давления игрока рассчитывается отдельно. Осада учитывает путь, защищённые блоки, конечные HP стен 1000/2000/8000 и 1000 HP реле. [Логика реле](https://github.com/Vlashex/HBM-Bunker/blob/b9ee408c9047fab1b49e437254077f8a459e304b/legacy/combat/README-RELAY-SIEGE.md) · [Оценка инвентаря](https://github.com/Vlashex/HBM-Bunker/blob/b9ee408c9047fab1b49e437254077f8a459e304b/legacy/coordinator/src/main/java/dev/deadearth/legacy/InventoryValuation.java)
4. **Режиссёр.** Сервер хранит состояние, список допустимых событий и очередь. Через [локальный мост](https://github.com/Vlashex/HBM-Bunker/blob/b9ee408c9047fab1b49e437254077f8a459e304b/legacy/coordinator/src/main/java/dev/deadearth/legacy/LocalControl.java) Python получает снимок, выбирает событие и отправляет решение. Сервер проверяет условия и применяет эффект. Каталог содержит 15 событий, 7 пулов волн, 48 следов и 73 звуковых записи. Имеет смысл сохранить Python, модели и админку. Потребуется адаптер протокола, включая ручные команды администратора и безопасное восстановление после перезапуска. [Комплект сервера](https://github.com/Vlashex/HBM-Bunker/blob/b9ee408c9047fab1b49e437254077f8a459e304b/tools/legacy_port.py#L272)

## Собственный координатор

[Сборщик](https://github.com/Vlashex/HBM-Bunker/blob/b9ee408c9047fab1b49e437254077f8a459e304b/tools/legacy_port.py) формирует один собственный JAR. В legacy/coordinator/src/main/java насчитано **85 файлов и 15 147 физических строк** вместе с комментариями и пробелами. Тесты отдельно — 11 Java-файлов, 2 496 строк. Заглушки компиляции и старый мод из корня исключены.

| Область | Строк Java | Как переносить |
| --- | ---: | --- |
| Общий пакет, включая кампанию, зоны, мост и адаптеры | 3 489 | Состояние кампании и расчёты отделить от реестров игры |
| Движок событий, разбор каталога и условия | 2 295 | Сохранить структуру данных и проверять одинаковыми сценариями |
| Сита, фермы и машины | 3 236 | Общие операции со слотами и энергией, тесты заполненного выхода |
| Генерация и климат | 2 563 | Сохранить математику, отдельно проверить чанки, освещение, лёд и таяние |
| Осады и защита | 2 139 | Поведение мобов и урон блокам в серверном тике |
| Материалы, инструменты, данные, трансформеры и прогрессия | 1 425 | Сопоставить идентификаторы, убрать привязку к JVM |

46 файлов вызывают методы через `Reflect.` (1 538 вхождений). [Трансформер](https://github.com/Vlashex/HBM-Bunker/blob/b9ee408c9047fab1b49e437254077f8a459e304b/legacy/coordinator/src/main/java/dev/deadearth/legacy/core/LegacyTransformer.java) меняет код мира, видимость и копание Epic Siege. Переносить на Rust нужно результат этих вмешательств. Восемь файлов CraftTweaker содержат 137 вызовов добавления рецептов по форме, 72 без формы и 44 удаления, в том числе по шаблону. В [данных прогрессии](https://github.com/Vlashex/HBM-Bunker/blob/b9ee408c9047fab1b49e437254077f8a459e304b/legacy/pack/config/dead-earth/progression.json) 198 обязательных позиций, 83 строки для сит и 101 положительная цена EMC. Генерируемые данные стоит получать из одних исходных таблиц.

## Все 27 сторонних модов

Источник — [full.mods.lock.json](https://github.com/Vlashex/HBM-Bunker/blob/b9ee408c9047fab1b49e437254077f8a459e304b/legacy/metadata/full.mods.lock.json). Вместе с координатором получается 28 JAR на клиенте и 25 на сервере. На первом этапе нужны только NTM, Ferrite и SRP Core. Остальные строки описывают возможные замены. В ссылках на каталог указана версия игры из записи конкретного мода. Кандидаты с пометкой 26.3 требуют отдельной адаптации. Совпадение версии Minecraft не гарантирует совпадения сборки SDK.

| Мод и версия в форке | Зачем нужен | Кандидат или действие |
| --- | --- | --- |
| SimpleStorageNetwork-1.12.2-2.0.1 | Раннее хранение | [Tom's Simple Storage · 26.4.1](https://github.com/horizon-rust/horizon-mods/blob/756c0a9fa17ab6b7cf5baf6db91fb252323ce4e3/mods/toms_storage.toml) для сети сундуков. Проверить крафт и цену входа. |
| CraftTweaker2-1.12-4.1.20.698 | Правила рецептов | Генерировать данные Horizon из таблиц форка. |
| NTM-CE-1.12.2-2.6.1.0 | Металлургия, энергия, оружие, турели | [NTM Oxidized](https://github.com/Prostochell-544/NTM-Oxidized/tree/fb4c759b32680482dc70a166993cc4668889de28) и Ferrite. Нет полного покрытия. |
| !mixinbooter-11.18 | Загрузка модификаций JVM | Убрать. Нужные изменения поведения проверить отдельно. |
| jei_1.12.2-4.22.0.1034 | Просмотр рецептов | [Jei · 26.4.1](https://github.com/horizon-rust/horizon-mods/blob/756c0a9fa17ab6b7cf5baf6db91fb252323ce4e3/mods/jei_horizon.toml). Проверить нестандартные машины. |
| CTM-MC1.12.2-1.0.2.31 | Соединённые текстуры, только клиент | Проверить модели и стыки, при необходимости заменить ресурсами. |
| SRParasites-1.12.2v1.9.21 | Паразиты и их эволюция | [srp_core](https://github.com/huozemetou/horizon-srp-rust/blob/4c60cbcff49f8c546b631810c32fd08e89c21a4c/horizon-native-mods/srp_core/horizon-mod.toml). Один владелец фазы, отдельные тесты ИИ. |
| EpicSiegeMod-13.169 | Осады и поведение мобов | Реализовать необходимые цели и правила разрушения средствами Horizon. |
| MysticalAgriculture-1.12.2-1.7.5 | Фермы ресурсов | [Mystical Agriculture · 26.4.1](https://github.com/horizon-rust/horizon-mods/blob/756c0a9fa17ab6b7cf5baf6db91fb252323ce4e3/mods/mysticalagriculture.toml) содержит базовую культуру. Проверить остальные семена и ускорители. |
| Cucumber-1.12.2-1.1.3 | Библиотека Mystical Agriculture | Java-библиотека не нужна при замене мода. |
| rftools-1.12-7.73 | Машины и автоматизация | [RFTools Base · 26.4.1](https://github.com/horizon-rust/horizon-mods/blob/756c0a9fa17ab6b7cf5baf6db91fb252323ce4e3/mods/rftoolsbase.toml) и [RFTools Utility · 26.3](https://github.com/horizon-rust/horizon-mods/blob/756c0a9fa17ab6b7cf5baf6db91fb252323ce4e3/mods/rftoolsutility.toml) частичные. Отобрать реальные машины. |
| rftoolspower-1.12-1.2.0 | Энергетика | [RFTools Power · 26.3](https://github.com/horizon-rust/horizon-mods/blob/756c0a9fa17ab6b7cf5baf6db91fb252323ce4e3/mods/rftoolspower.toml) частичный. Проверить FE и единицы энергии. |
| mcjtylib-1.12-3.5.4 | Библиотека RFTools и XNet | Использовать зависимости выбранных Rust-портов. |
| xnet-1.12-1.8.2 | Передача ресурсов | [XNet · 26.4.1](https://github.com/horizon-rust/horizon-mods/blob/756c0a9fa17ab6b7cf5baf6db91fb252323ce4e3/mods/xnet.toml). Есть предметный канал, GUI и энергия не покрыты полностью. |
| Hwyla-1.8.26-B41_1.12.2 | Подсказки Hwyla | [Jade (1:1 port) · 26.4.1](https://github.com/horizon-rust/horizon-mods/blob/756c0a9fa17ab6b7cf5baf6db91fb252323ce4e3/mods/jade_port.toml) как замена. |
| vintagefix-0.7.2 | Оптимизация Forge | Исключить, замерить производительность нового клиента. |
| entityculling-1.12.2-1.6.3 | Отсечение невидимых объектов, только клиент | Проверить встроенный рендерер. |
| appliedenergistics2-rv6-stable-7 | ME-сеть и автокрафт | [Applied Energistics 2 (unofficial Horizon port) · 26.4.1](https://github.com/horizon-rust/horizon-mods/blob/756c0a9fa17ab6b7cf5baf6db91fb252323ce4e3/mods/ae2_horizon.toml). Проверить физические ячейки и двойной учёт. |
| ProjectE-1.12.2-PE1.4.1 | Обмен через EMC | [Transmuta · 26.4.1](https://github.com/horizon-rust/horizon-mods/blob/756c0a9fa17ab6b7cf5baf6db91fb252323ce4e3/mods/transmuta.toml). Обязателен запрет автоматической оценки технологий. |
| exnihilocreatio-1.12.2-0.4.7.2 | Сита и дропы | Воссоздать нужные сетки и таблицы наград. |
| ExCompressum_1.12.2-3.0.32 | Сжатие и автоматизация просеивания | Сохранить стоимость партии и отсутствие потерь. |
| Forgelin-1.8.4 | Среда Kotlin для Forge | Убрать при переходе на Rust. |
| SimpleDifficulty-1.12.2-0.3.9 | Жажда | Восстановить водный баланс, не дублировать собственный климат. |
| XL-Food-Mod-1.12.2-1.9.2 | Еда и растения | [Farmer's Delight · 26.4.1](https://github.com/horizon-rust/horizon-mods/blob/756c0a9fa17ab6b7cf5baf6db91fb252323ce4e3/mods/farmersdelight.toml) как замена с перенастройкой семян. |
| inventorysorter-1.12.2-1.13.3+57 | Сортировка | [Inventory HUD Tweaks · 26.4.1](https://github.com/horizon-rust/horizon-mods/blob/756c0a9fa17ab6b7cf5baf6db91fb252323ce4e3/mods/invtweaks.toml). Исключить служебные слоты машин. |
| journeymap-1.12.2-5.7.1 | Карта, только клиент | [World Map & Waypoints · 26.3](https://github.com/horizon-rust/horizon-mods/blob/756c0a9fa17ab6b7cf5baf6db91fb252323ce4e3/mods/world_map_waypoints.toml) как ориентир, проверить версию. |
| bonsaitrees-1.1.4-b170 | Выращивание деревьев | Два горшка, буфер дропа и остановка при полном сундуке. |

## Границы повторного использования

- **HBM.** В [NTM Oxidized](https://github.com/Prostochell-544/NTM-Oxidized/tree/fb4c759b32680482dc70a166993cc4668889de28) найдено 910 JSON-деклараций предметов, 319 блоков, 842 файла рецептов. Есть код генератора, сети, аккумуляторов, дробилки, домны и пресса. Наличие моделей не доказывает рабочую машину. У оригинального HBM CE 2.6.1.0 в каталоге JAR — 4 010 классов без символа $ внутри com/hbm, в том числе 407 в tileentity и 606 в render. Полный каталог техники и оружия исключён из оценки. [Версия HBM](https://modrinth.com/mod/ntm-ce/version/2.6.1.0)
- **Паразиты.** В [srp_core](https://github.com/huozemetou/horizon-srp-rust/blob/4c60cbcff49f8c546b631810c32fd08e89c21a4c/horizon-native-mods/srp_core/src/lib.rs) есть 143 описания типов сущностей. Названия всех 18 паразитов для волн и всех 25 для осад присутствуют, 33 уникальных. Сравнение без префикса пространства имён. ИИ, модели и анимацию надо проверять в игре. В Rust есть самостоятельное развитие, а также [относительный путь к файлу состояния](https://github.com/huozemetou/horizon-srp-rust/blob/4c60cbcff49f8c546b631810c32fd08e89c21a4c/horizon-native-mods/srp_core/src/lib.rs#L2420). При нескольких мирах надо разделять сохранения.
- **Оборона.** Цели движения есть в [EntityPart](https://github.com/horizon-rust/horizon/blob/d586e2fccfb674c6a275b197afe5a36ec8d92580/docs/modding/src/concepts/parts/entity-parts-and-mob-goals.md), запись в мир требует отдельного серверного обработчика. Проверять, что моб не ломает блок во время защиты, не наносит удар из выгруженного чанка и не даёт второй дроп после восстановления. Для начала хватит одного вида паразита и одного типа турели.
- **ME.** [AE2 API 0.4](https://github.com/gtlux34/ae2-horizon/blob/37933a7d145de5d464c0a3faa3133ac8376ce2eb/docs/API_04.md) умеет читать объём в сети. Два интерфейса одной сети могут задвоить запасы, а сеть может пересекать границу зоны. Для первоначальной сборки проще считать обычные сундуки и отключить оценку ME до проверки физических ячеек.

## Сопоставление HBM

Для текстовых .json, .cfg, .zs в legacy/pack извлечены буквальные ссылки hbm:имя. Сравнение с именами файлов в data/ntm/horizon/item и block без пространства имён и метаданных. Не учитываются динамические обращения из кода, транзитивные ингредиенты, эквивалентные переименования и работа моделей. Отдельно проверять варианты hbm:circuit с метаданными 7, 8, 9. В скриптах совпало 11 из 16 базовых имён, по пакету целиком 50 из 66.

| Имя в HBM | В скриптах | Декларация в NTM |
| --- | --- | --- |
| asbestos_boots | — | нет точного имени |
| asbestos_helmet | — | нет точного имени |
| asbestos_legs | — | нет точного имени |
| asbestos_plate | — | нет точного имени |
| battery_advanced | да | нет точного имени |
| battery_generic | да | нет точного имени |
| circuit | да | нет точного имени |
| ingot_copper | да | нет точного имени |
| ore_copper | — | нет точного имени |
| ore_uranium | — | нет точного имени |
| screwdriver | да | нет точного имени |
| turret_howard | — | нет точного имени |
| turret_jeremy | — | нет точного имени |
| turret_maxwell | — | нет точного имени |
| turret_richard | — | нет точного имени |
| turret_sentry | — | нет точного имени |
| fluorite | — | предмет |
| ingot_aluminium | да | предмет |
| ingot_beryllium | — | предмет |
| ingot_boron | — | предмет |
| ingot_cobalt | — | предмет |
| ingot_lead | да | предмет |
| ingot_mox_fuel | — | предмет |
| ingot_plutonium_fuel | — | предмет |
| ingot_silicon | да | предмет |
| ingot_steel | — | предмет |
| ingot_titanium | да | предмет |
| ingot_tungsten | да | предмет |
| ingot_uranium | — | предмет |
| ingot_uranium_fuel | — | предмет |
| niter | да | предмет |
| nugget_beryllium | — | предмет |
| nugget_cobalt | — | предмет |
| nugget_lead | — | предмет |
| nugget_uranium | — | предмет |
| ore_aluminium | — | блок |
| ore_beryllium | — | блок |
| ore_cobalt | — | блок |
| ore_gneiss_lithium | — | блок |
| ore_lead | — | блок |
| ore_thorium | — | блок |
| ore_titanium | — | блок |
| ore_tungsten | — | блок |
| plate_aluminium | — | предмет |
| plate_copper | — | предмет |
| plate_dura_steel | да | предмет |
| plate_gold | — | предмет |
| plate_iron | да | предмет |
| plate_lead | — | предмет |
| plate_steel | да | предмет |
| plate_titanium | да | предмет |
| powder_aluminium | — | предмет |
| powder_beryllium | — | предмет |
| powder_boron | — | предмет |
| powder_cobalt | — | предмет |
| powder_copper | — | предмет |
| powder_gold | — | предмет |
| powder_iron | — | предмет |
| powder_lead | — | предмет |
| powder_lithium | — | предмет |
| powder_steel | — | предмет |
| powder_thorium | — | предмет |
| powder_titanium | — | предмет |
| powder_tungsten | — | предмет |
| powder_uranium | — | предмет |
| sulfur | да | предмет |
