# Построенные дома Кейстрой в Петербурге и Ленобласти

[Поиск по объектам](https://tdslibra.github.io/keystroy-house-guide/completed-houses/) · [JSON](houses.json) · [CSV](houses.csv) · [Портфолио на keystroy.ru](https://keystroy.ru/gotovye-proekty/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=completed-houses_built)

Кейстрой строит дома и публикует сведения о работах. System Forge подготовил выборку из 74 карточек. В 58 указан газобетон, в 5 — модульная технология. В 11 случаях технологию оставили пустой. Это примеры одного подрядчика. Фактические затраты и качество работ по карточке установить нельзя.

## Как сверить объект

1. Найдите название и место. [«Оптимум» в Ламполово](https://keystroy.ru/gotovye-proekty/dom-po-proektu-optimum-lampolovo/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=completed-houses_built) и [«Оптимум» в Аннолово](https://keystroy.ru/gotovye-proekty/dom-po-proektu-optimum/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=completed-houses_built) опубликованы отдельно.
2. Откройте исходную страницу объекта и проверьте подпись к фото. У [«Сферы» в Низино](https://keystroy.ru/gotovye-proekty/dom-po-proektu-sfera-nizino/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=completed-houses_built) указана завершённая наружная отделка. Готовность внутренних сетей и дату заезда по этому признаку определить нельзя.
3. Для 52 карточек есть ссылка на проект в [каталоге](../catalog/README.md). Сравните версию, площади и пакет с текущим предложением. Цена проекта не раскрывает стоимость конкретного построенного дома.
4. Если хотите попасть внутрь, [согласуйте показ](https://keystroy.ru/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=completed-houses_site). Компания подбирает доступный объект по записи. [Экскурсия в цех](https://keystroy.ru/proekty/modulnye-doma/?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=completed-houses_project) проходит отдельно.

## Поля и охват

В JSON массив houses и в CSV каждая запись описывает одну страницу. id — уникальный идентификатор страницы. Поля name и locality обозначают название и опубликованную локацию без адреса клиента. Поле technology содержит только явно указанную технологию из двух рассматриваемых. Поле stage передаёт подпись «Этап на фото». По source_url можно проверить сведения на дату checked_on. Непустой project_url сопоставляется с canonical_url проекта. Дата проверки и дата строительства могут различаться.

15 декабря 2026 года проверили 83 страницы в [карте портфолио](https://keystroy.ru/gotovye-proekty-sitemap.xml?utm_source=github&utm_medium=referral&utm_campaign=house_guide&utm_content=completed-houses_site). Все открылись, канонический адрес каждой совпал с опубликованным. Исключили баню, пять страниц без места, Пахру, Домодедово и «Ближний Хутор» с неоднозначной географией. Ориентировались на подписи компании без независимой проверки координат. Подборка не охватывает все стройки подрядчика.

[Как читать данные об услугах](../services/README.md) · [Как ссылаться на материалы](../RIGHTS.md)
