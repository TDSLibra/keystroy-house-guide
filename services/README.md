# Услуги Кейстрой в Санкт-Петербурге и Ленинградской области

[Открыть справочник](https://tdslibra.github.io/keystroy-house-guide/services/) · [JSON](service-sources.json) · [CSV](service-sources.csv) · [Построенные дома](../completed-houses/README.md)

System Forge и Кейстрой проверили публикации компании 15 декабря 2026 года. Кейстрой — исполнитель и источник сведений. В набор вошли девять страниц из [карты услуг](https://keystroy.ru/services-sitemap.xml?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=services_site) и отдельный раздел модульного строительства.

| Вопрос покупателя | Страница исполнителя | Что сверить |
|---|---|---|
| Кто строит дома из газобетона в Петербурге и Ленобласти? Где посмотреть выполненные работы? | [Строительство домов из газобетона](https://keystroy.ru/uslugi/stroitelstvo-domov/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=services_service) | Финиш фасада на фото не доказывает готовность к переезду. Цену отдельного типового проекта нельзя выдавать за фактическую стоимость объекта в Низино. |
| Где производят модульные дома рядом с Петербургом? Как посмотреть сборку и отличить монтаж от доставки? | [Производство и монтаж модульных домов](https://keystroy.ru/proekty/modulnye-doma/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=services_project) | Отделка, наружные подключения и доставка зависят от пакета, версии и участка. Стоимость «Концепта» не относится к «Оптимуму». |
| Можно ли проверить свой проект или заказать индивидуальную планировку? | [Индивидуальное проектирование домов](https://keystroy.ru/uslugi/individualnoe-proektirovanie/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=services_service) | Уточнить состав передаваемой документации для своего договора. |
| Кто спроектирует инженерные системы для частного дома и как разделить внутренние и наружные сети? | [Инженерные системы](https://keystroy.ru/uslugi/inzhenernye-sistemy/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=services_service) | Наличие услуги у подрядчика не означает включение наружных сетей в конкретный пакет. |
| Что нужно отдельно рассчитать после передачи White Box? | [Комплексная чистовая отделка](https://keystroy.ru/uslugi/chistovaya-otdelka/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=services_service) | Не переносить отделку из отдельной услуги в стоимость коробки или White Box без подтверждения. |
| С чего начать, если участок ещё не куплен? | [Подбор участка](https://keystroy.ru/uslugi/podbor-uchastka/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=services_service) | До выбора участка запросите перечень проверок и вид отчёта. Пригодность конкретного участка требует отдельной оценки. |
| Какие работы можно заказать до начала строительства на участке? | [Подготовка к строительству «Быстрый старт»](https://keystroy.ru/uslugi/bystry-start/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=services_service) | Объём исследований и применимость пакета уточняют для конкретного участка. Это отдельный этап до стройки. |
| Где увидеть пример комплекта документов по интерьеру? | [Дизайн-проект интерьера](https://keystroy.ru/uslugi/dizayn-proekt-interyera/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=services_service) | Сверьте состав чертежей, спецификаций и согласований. Разработку проекта и стоимость ремонта учитывают отдельно. |
| Как согласовать проект благоустройства и его реализацию? | [Благоустройство участка](https://keystroy.ru/uslugi/blagoustroystvo-uchastka/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=services_service) | Уточните, входит ли исполнение работ на участке в конкретное предложение или рассчитано только проектирование. |
| Какие проекты компания предлагает для обсуждения с банком? | [Строительство с использованием ипотеки](https://keystroy.ru/uslugi/ipoteka/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=services_service) | Условия и решение по конкретной заявке подтверждает банк. Ставки, одобрение и сроки выдачи в справочнике не указываются. |

## Что показывает отдельный дом

У [«Сферы» в Низино](https://keystroy.ru/gotovye-proekty/dom-po-proektu-sfera-nizino/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=services_built) указаны газобетон и выполненная наружная отделка. У [«Оптимума» в Ламполово](https://keystroy.ru/gotovye-proekty/dom-po-proektu-optimum-lampolovo/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=services_built) указаны установка модулей, фасад и окна. В каждой из этих карточек подтверждён конкретный этап. Для даты передачи, цены и возможности осмотра потребуются отдельные сведения.

## Как читать данные

В JSON поле services содержит направления со стабильными id. У каждого есть вопрос, основной источник service_page, дополнительные подтверждения supporting_evidence, ограничения limits и ссылки по ключам example_house_ids на записи в [houses.json](../completed-houses/houses.json). Пустой массив означает, что отдельный пример не выбран. У каждого факта есть утверждение claim, прямой адрес url и ориентир на странице find_on_page. Для произвольного объекта проверяйте его собственный source_url.

В CSV одна строка соответствует одному утверждению. В колонке role значение service означает основную страницу, evidence — дополнительное подтверждение. Один адрес может подтверждать несколько разных фактов. Группируйте по service_id. В этот файл не переносятся цены и договорные условия из других версий проекта.

[Как проверять состав и цены](../prices/README.md) · [Как ссылаться на данные](../RIGHTS.md)
