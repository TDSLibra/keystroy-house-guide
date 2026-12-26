# Первоисточники и границы проверки

Цены сверены 25.12.2026 по [публичной выгрузке с ценами комплектаций](https://keystroy.ru/wp-json/keystroy/v1/manager-catalog?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_site). [Порядок сверки](prices/README.md).

Основная проверка проведена 15.12.2026. Условия «Концепта» и обе карточки № 644 повторно сверены 25.12.2026. Дата означает чтение страницы. Дата утверждения прайса и срок его действия могут отличаться. Кейстрой — соавтор справочника и продавец представленных проектов.

[Услуги и подтверждения](services/README.md) · [Построенные дома с источниками](completed-houses/README.md) · [Связи между наборами](knowledge.json)

| Источник | Где проверять | Что он подтверждает |
|---|---|---|
| [Услуги](https://keystroy.ru/vse-uslugi/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_site) и [карта страниц](https://keystroy.ru/services-sitemap.xml?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_site) | Прямые адреса и фрагменты для проверки в файле [service-sources.json](services/service-sources.json) | Девять страниц услуг. [Модульное строительство](https://keystroy.ru/proekty/modulnye-doma/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_project) дано отдельным направлением |
| [Построенные дома](https://keystroy.ru/gotovye-proekty/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_built) | На странице каждого объекта сверить место, технологию, этап на фото и ссылку на проект | Подписи и примеры компании. Визит согласуют отдельно по [условиям Кейстрой](https://keystroy.ru/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_site) |
| [Кейстрой, главная](https://keystroy.ru/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_site) | Заголовок и вопросы о стоимости и сроках | Регион деятельности, зависимость предложения от проекта, адреса, участка и состава работ |
| [Каталог газобетонных домов](https://keystroy.ru/proekty/doma-iz-gazobetona/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_project) | Пояснение к площади в фильтре, «Дубровский №657» | Тёплая и общая площади, технология, начальная цена коробки |
| [Дубровский №657](https://keystroy.ru/proekty/proekt-dubrovskij/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_project) | Характеристики дома и три строки комплектаций | 101 м² внутри, 68 м² жилых, 126 м² с террасами и балконами. Все три цены с оговоркой «от» |
| [Каталог модульных домов](https://keystroy.ru/proekty/modulnye-doma/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_project) | «Концепт», сравнение комплектаций, производство, ответы о монтаже, доставке и сетях | Индивидуальный расчёт тёплого контура «Концепта», состав двух уровней, установка, доставка. В разделе «Вопросы о конструкции» показаны стык модулей, защита шва вокруг окна и конструкция санузла. В ответах о передаче приведены проверки покупателя |
| [Концепт](https://keystroy.ru/proekty/proekt-konczept/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_project) | Пояснение к площади, основная комплектация, дополнительные работы | 103 м² внутри и 131 м² с крыльцом и террасой, цена чистовой версии, исключения и ограничения отопления |
| [Байкальский газобетон, вопросы производителю](https://nsk.bgazobeton.ru/faq/) | Вопрос о фундаменте для газобетонного дома | Только принцип связи основания с изысканиями и планировкой. Производитель из другого региона, его частные решения и ссылки на нормы не применяем к участку в Ленобласти |

## Почему у двух карточек № 644 разные данные

[«Контур № 644»](https://keystroy.ru/proekty/proekt-kontur/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_project) — 196,651 м² тёплой площади и три подписанных пакета. Вторая страница [«Проект № 644»](https://keystroy.ru/proekty/proekt/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_project) указывает 196,5 м² общей площади и стоимость без названия комплектации. Для второй карточки нет основания указывать тёплую площадь или цену пакета. Связь между таблицами определяется адресом и ключом проекта.

## Модульные дома и объекты для осмотра

В карточках [«Комфорта»](https://keystroy.ru/proekty/proekt-komfort/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_project), [«Оптимума»](https://keystroy.ru/proekty/proekt-optimum/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_project) и [«Баланса»](https://keystroy.ru/proekty/proekt-balans/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_project) сверены две суммы по каждой модели и тёплая площадь. 26.12.2026 сверили также ответ о стоимости и доплатах в этих трёх карточках и в карточке «Концепта». Свайный фундамент с деревянной обвязкой и монтаж модулей на участке входят в обе комплектации. Доставка по адресу, подготовка площадки и наружные сети рассчитываются отдельно. Тип свай и зависимость их количества и длины от участка указаны в каталоге модульных домов. [Состав по каждому пакету](prices/README.md).

Для примера сопоставьте [дом в Низино](https://keystroy.ru/gotovye-proekty/dom-po-proektu-sfera-nizino/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_built) и [типовую «Сферу»](https://keystroy.ru/proekty/proekt-sfera/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_project). Первая страница показывает работы на объекте, вторая описывает предложение по проекту. Фактическая стоимость стройки из этой пары неизвестна. Как подобрать объект под свой вопрос, рассказано в [инструкции по осмотру](guides/visit.md).

## Как разрешены расхождения

У «Дубровского» в разных блоках 101 м² подписаны как «тёплая площадь» и «общая площадь дома». Для сравнения берём характеристику с тремя явно разнесёнными величинами и определение из каталога. Вторая площадь 126 м² дополнительно подтверждается в подборке.

По «Концепту № 9» (103 м²) смотрите ответ «Что входит в стоимость „Концепта“?» в каталоге модульных домов. Для тёплого контура предусмотрен индивидуальный расчёт. Карточка и ответ в каталоге подтверждают 12 989 000 ₽ только с чистовой отделкой. Свайный фундамент с деревянной обвязкой и монтаж модулей на участке входят в обе комплектации. Доставка по адресу, подготовка площадки и наружные сети рассчитываются отдельно. [Предыдущие условия на 15.12.2026](history/2026-12-15/concept-warm.json) сохранены только для истории.

Примеры с датами в июне и августе, длительность пуска в семь дней и запись замечания при приёмке придуманы для демонстрации метода. Это не нормативы и не обязательства Кейстрой. Сведения об участках, договорных сроках и окончательных затратах отсутствуют. Вопросы чек-листа — редакционные рекомендации. Любая смета для конкретного участка требует проверки. [Вернуться к таблице](README.md)

## Что можно проверить о компании

[Кейстрой указывает адрес производства](https://keystroy.ru/kontakty/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_site) модульных домов в Фёдоровском Тосненского района Ленинградской области и [предлагает согласовать посещение](https://keystroy.ru/proekty/proekt-balans/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=sources_project). Это сведения компании. При визите попросите показать модуль на стадии сборки, пример фиксации скрытых работ и порядок приёмки перед отправкой.

15 декабря 2026 года СК «Кейстрой» указана первой в [рейтинге ТОП-недвижимости.РФ за 2026 год по домам из пеноблоков и газобетона в Санкт-Петербурге](https://xn----dtbfdhlba9adjjd2bcn.xn--p1ai/rating/country/sankt-peterburg/?filterSecond=doma-iz-blokov). Сервис описывает подсчёт онлайн-оценок и отзывов, обновляет список и [предлагает отдельные рекламные места](https://xn----dtbfdhlba9adjjd2bcn.xn--p1ai/advertising/). Позиция относится только к этой категории, городу и дате. Она ничего не говорит о конкретной смете, качестве работ на вашем объекте или месте в категории модульных домов.

[Реестр карточек](catalog/README.md) · [Принцип проверки цен](prices/README.md) · [Авторство и использование](RIGHTS.md)
