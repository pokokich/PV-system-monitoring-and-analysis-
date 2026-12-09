/* What each indicator tile shows, for the "i" button on the tile (PV.tiles).
 * Key: the tile label in Bulgarian. Each entry: [what it shows, how it is counted, what a good value is]
 * in Bulgarian and in English (German below, by the same key); an empty string leaves the line out.
 */
"use strict";

window.KPI_INFO = {
  // ------------------------------------------------------------ Обзор
  "PV производство": {
    bg: ["Енергията, която панелите са произвели за избрания период.", "Сума от мощността на панелите по 5-минутни интервали от Deye.", "Сравни със „Производство спрямо PVGIS“ на страница Цели."],
    en: ["Energy produced by the panels in the selected period.", "Sum of the panel power over 5-minute intervals from Deye.", "Compare with “Production vs. PVGIS” on the Goals page."],
  },
  "Консумация на дома": {
    bg: ["Целият ток, който домът е изразходвал, независимо откъде е дошъл: панели, батерия или мрежа.", "Сума от товара по 5-минутни интервали. Където има фактура и електромерът отчита повече от Deye, разликата се добавя.", "Големи товари (електромобил, бойлер, термопомпа) я определят."],
    en: ["All electricity the home used, wherever it came from: panels, battery or grid.", "Sum of the load over 5-minute intervals. Where an invoice shows more than Deye measured, the difference is added.", "Large loads (EV, water heater, heat pump) drive it."],
  },
  "Импорт от мрежата": {
    bg: ["Токът, купен от мрежата.", "По Deye; там, където има фактура, се ползва електромерът.", "Колкото по-малко, толкова по-добре."],
    en: ["Electricity bought from the grid.", "From Deye; where an invoice exists, the utility meter is used.", "The lower, the better."],
  },
  "Заряд на батерията": {
    bg: ["Енергията, вкарана в батерията, предимно от излишъка на панелите.", "Сума от мощността на заряд по 5-минутни интервали.", ""],
    en: ["Energy put into the battery, mostly from the panels' surplus.", "Sum of the charging power over 5-minute intervals.", ""],
  },
  "Разряд на батерията": {
    bg: ["Енергията, която батерията е дала на дома, най-вече вечер и нощем.", "Сума от мощността на разряд по 5-минутни интервали.", "Колкото повече, толкова по-малко ток се купува нощем."],
    en: ["Energy the battery gave to the home, mostly in the evening and at night.", "Sum of the discharging power over 5-minute intervals.", "The more, the less electricity is bought at night."],
  },
  "Нетна полза за деня": {
    bg: ["Колко пари е спестила системата за избрания ден.", "Сметката, ако нямаше PV, минус реалната сметка, по тарифите с ДДС за всяка зона (ден/нощ).", "Над 0 € значи, че системата печели."],
    en: ["How much money the system saved on the selected day.", "The bill without PV minus the real bill, at the day/night tariffs incl. VAT.", "Above 0 € means the system is paying off."],
  },

  // ------------------------------------------------------------ Производство
  "Добив на kWp (специфичен)": {
    bg: ["Колко kWh е дал всеки киловат инсталирана мощност. Така периоди с различен брой панели се сравняват честно.", "PV производство / инсталирани kWp за всеки ден (по датираните записи за панелите).", "Сравни с PVGIS за твоето място на страница Цели (в Централна Европа ~1 000–1 400 kWh/kWp за година)."],
    en: ["How many kWh each installed kilowatt produced, so periods with a different number of panels compare fairly.", "PV production / installed kWp for each day (from the dated panel records).", "Compare with PVGIS for your location on the Goals page (Central Europe ~1,000–1,400 kWh/kWp a year)."],
  },
  "Пикова PV мощност": {
    bg: ["Най-високата мощност от панелите в периода.", "Максимум от 5-минутните кадри на Deye.", "Над 15 kW не може: това е лимитът на инвертора."],
    en: ["The highest power from the panels in the period.", "Maximum of Deye's 5-minute frames.", "It cannot exceed 15 kW: that is the inverter's limit."],
  },
  "Покрив, специфичен добив": {
    bg: ["Добивът на kWp на първия масив (MPPT1).", "Енергия от PV1 / kWp на масива от Настройки; само за дните с данни по стрингове.", "Масивът без сянка и с по-добра посока трябва да е по-високо."],
    en: ["Yield per kWp of the first array (MPPT1).", "PV1 energy / kWp of the array from Settings; only days with per-string data.", "The array with less shade and better orientation should be higher."],
  },
  "Навес, специфичен добив": {
    bg: ["Добивът на kWp на втория масив (MPPT2).", "Енергия от PV2 / kWp на масива от Настройки; само за дните с данни по стрингове.", "Разлика от над 10–15% при сходна посока е знак за сянка, замърсяване или повреда."],
    en: ["Yield per kWp of the second array (MPPT2).", "PV2 energy / kWp of the array from Settings; only days with per-string data.", "A gap above 10–15% with similar orientation points to shade, dirt or a fault."],
  },
  "Инвертор, макс. температура": {
    bg: ["Най-високата температура на радиатора на инвертора (AC страната).", "Максимум от кадрите на Deye; DC температура API-то не дава.", "До ~60 °C е нормално; над 70 °C инверторът намалява мощността."],
    en: ["The highest temperature of the inverter heat sink (AC side).", "Maximum of Deye's frames; the API does not give the DC temperature.", "Up to ~60 °C is normal; above 70 °C the inverter reduces power."],
  },
  "Наличност на данните": {
    bg: ["Каква част от времето има данни от инвертора. Ниска стойност значи прекъсване на връзката, а не непременно спрял инвертор.", "Време с 5-минутни кадри / цялото време в периода.", "Близо до 100%."],
    en: ["Share of the time with data from the inverter. A low value means a lost connection, not necessarily a stopped inverter.", "Time covered by 5-minute frames / the whole period.", "Close to 100%."],
  },
  "Аларми на инвертора": {
    bg: ["Брой аларми на инвертора от началото.", "Колекторът ги чете от Deye (/device/alertList) веднъж на час.", "Обяснение, причини и какво да се провери за всяка – в „Здраве“."],
    en: ["Number of inverter alarms since the start.", "The collector reads them from Deye (/device/alertList) once an hour.", "Explanation, causes and what to check for each one are on the Health page."],
  },

  // ------------------------------------------------------------ Батерия
  "Заряд мин. / макс. (SOC)": {
    bg: ["Най-ниското и най-високото ниво на заряд на батерията в периода (SOC, % от капацитета). Това е измерено, не настройката.", "Минимум и максимум от 5-минутните кадри; под числото е денят на минимума и дали е под минималния SOC от настройките тогава.", "Минимумът обикновено е колкото настройката; по-ниско значи изключение (напр. при смяна на модули или настройки). Редовно 100% ускорява стареенето."],
    en: ["The lowest and highest battery state of charge in the period (SOC, % of capacity). This is measured, not the setting.", "Minimum and maximum of the 5-minute frames; below the number is the day of the minimum and whether it was below the minimum SOC set at the time.", "The minimum is usually the setting; lower means an exception (e.g. while modules or settings were changed). Sitting at 100% often speeds up ageing."],
  },
  "Пълни цикли за периода": {
    bg: ["Колко пъти батерията е разредена изцяло, ако съберем всички частични разреждания.", "Целия разряд в периода / капацитета на целия пакет към края на периода, както в Обзор и Здраве.", "LFP батериите обикновено са за ~6 000 цикъла; ~150 на година е леко натоварване."],
    en: ["How many times the battery was fully discharged, adding up all partial discharges.", "All discharge in the period / capacity of the whole pack at the end of the period, as on Overview and Health.", "LFP batteries are typically rated for ~6,000 cycles; ~150 a year is a light load."],
  },
  "Отдадено / заредено": {
    bg: ["Енергията, която батерията е отдала, и тази, която е получила.", "Суми по 5-минутни интервали.", ""],
    en: ["Energy the battery gave out and energy it took in.", "Sums over 5-minute intervals.", ""],
  },
  "Ефективност на батерията": {
    bg: ["Колко от заредената енергия батерията връща обратно; останалото са загуби при зареждане и разреждане.", "Разряд / заряд за периода. За кратки периоди се влияе от разликата в заряда в началото и в края.", "Над 90% е добре за LFP батерия."],
    en: ["How much of the charged energy the battery gives back; the rest is lost in charging and discharging.", "Discharge / charge for the period. Over short periods it is affected by the difference in charge at the start and end.", "Above 90% is good for an LFP battery."],
  },
  "Време на пълна батерия": {
    bg: ["Колко часа на ден батерията стои на 100%. Тогава излишъкът от панелите се губи (нулев износ).", "Средно на ден, време със SOC ≥ 99%.", "По-малко е по-добре за батерията и значи по-малко загубен ток."],
    en: ["Hours a day the battery sits at 100%. Then the panels' surplus is lost (zero export).", "Average per day, time with SOC ≥ 99%.", "Less is better for the battery and means less wasted energy."],
  },
  "Време на минимума": {
    bg: ["Колко часа на ден батерията е изтощена: на минималния SOC от настройките или под него.", "Средно на ден с данни за SOC, време със SOC ≤ минималния SOC, валиден за всеки ден (Настройки → Батерия); под числото са настройките за периода.", "Малко часа: батерията стига за нощта. Много часа: домът тече от мрежата, по-голям пакет или по-малко нощен товар биха помогнали."],
    en: ["Hours a day the battery is empty: at the minimum SOC from the settings or below it.", "Average per day with SOC data, time with SOC ≤ the minimum SOC valid on each day (Settings → Battery); below the number are the settings for the period.", "Few hours: the battery lasts the night. Many hours: the home runs from the grid, a bigger pack or less night load would help."],
  },
  "Батерията се пълни около": {
    bg: ["Типичният час, в който батерията стига 100%. След него излишъкът от панелите се губи.", "Медиана на първия час със SOC ≥ 99%, само в дните, в които се е напълнила.", "Колкото по-късно, толкова по-малко се губи."],
    en: ["The typical time the battery reaches 100%. After that the panels' surplus is lost.", "Median of the first time with SOC ≥ 99%, only on days it filled up.", "The later, the less is lost."],
  },
  "Нощта от батерията": {
    bg: ["Каква част от нощния ток идва от батерията, а не от мрежата.", "Разряд в нощната тарифа / консумация в нощната тарифа.", "Целта е на страница Цели; нощно зареждане на електромобил я сваля."],
    en: ["Share of night-time electricity that comes from the battery rather than the grid.", "Discharge in the night tariff / consumption in the night tariff.", "The goal is on the Goals page; charging an EV at night pulls it down."],
  },
  "Макс. температура на батерията": {
    bg: ["Най-високата температура на батерията; под нея са градусо-часовете над 35 °C.", "Максимум от кадрите на Deye.", "Под 35 °C; над това батерията старее по-бързо."],
    en: ["The highest battery temperature; below it, the degree-hours above 35 °C.", "Maximum of Deye's frames.", "Below 35 °C; above that the battery ages faster."],
  },

  // ------------------------------------------------------------ Потребление и мрежа
  "Внос от мрежата": {
    bg: ["Токът, купен от мрежата за периода, и най-високата мощност на вноса.", "По Deye; където има фактура, по електромера.", "Колкото по-малко, толкова по-добре."],
    en: ["Electricity bought from the grid in the period, and the highest import power.", "From Deye; where an invoice exists, from the utility meter.", "The lower, the better."],
  },
  "Внос дневна / нощна тарифа": {
    bg: ["Купеният ток, разделен по тарифи. Нощният е по-евтин.", "Нощна тарифа 23–07 ч. април–октомври и 22–06 ч. ноември–март.", "По-добре повече да е нощен, отколкото дневен."],
    en: ["Bought electricity split by tariff. Night is cheaper.", "Night tariff 23–07 h April–October and 22–06 h November–March.", "Better more at night than during the day."],
  },
  "Износ към мрежата": {
    bg: ["Токът, отдаден към мрежата.", "Инверторът е на нулев износ, затова е почти 0; излишъкът се губи.", "При договор за продажба би носил пари."],
    en: ["Electricity sent to the grid.", "The inverter is set to zero export, so it is almost 0; the surplus is lost.", "With a sales contract it would earn money."],
  },
  "Ползвано направо от панелите": {
    bg: ["Токът от панелите, изразходван от дома веднага, без да минава през батерията.", "PV − заряд от PV − износ, по 5-минутни интервали.", "Това е най-евтиният ток: няма загуби в батерията."],
    en: ["Panel electricity the home used straight away, without going through the battery.", "PV − charging from PV − export, per 5-minute interval.", "This is the cheapest electricity: no battery losses."],
  },
  "Самозадоволяване (без мрежа)": {
    bg: ["Каква част от консумацията на дома е покрита без мрежата, от панелите и батерията.", "(консумация − внос) / консумация.", "Целта е 75%."],
    en: ["Share of the home's consumption covered without the grid, by the panels and battery.", "(consumption − import) / consumption.", "The goal is 75%."],
  },
  "Самопотребление (ползвано у дома)": {
    bg: ["Каква част от произведения ток е използвана у дома (направо или през батерията), а не изнесена.", "(PV − износ) / PV. При нулев износ е почти 100%; загубеното заради пълна батерия не се вижда тук, а в „Пропусната енергия“.", ""],
    en: ["Share of produced electricity used at home (directly or via the battery) rather than exported.", "(PV − export) / PV. With zero export it is almost 100%; energy lost because the battery is full shows in “Missed energy”, not here.", ""],
  },
  "Нощно покритие от батерията": {
    bg: ["Каква част от нощния ток идва от батерията, а не от мрежата.", "Разряд в нощната тарифа / консумация в нощната тарифа.", "Целта е на страница Цели; нощно зареждане на електромобил я сваля."],
    en: ["Share of night-time electricity that comes from the battery rather than the grid.", "Discharge in the night tariff / consumption in the night tariff.", "The goal is on the Goals page; charging an EV at night pulls it down."],
  },
  "Заряд на батерията от мрежата": {
    bg: ["Токът от мрежата, вкаран в батерията.", "Заряд над PV мощността в същите 5 минути.", "Нормално е близо до 0, освен ако не е настроено зимно зареждане на нощна тарифа."],
    en: ["Grid electricity put into the battery.", "Charging above PV power in the same 5 minutes.", "Normally close to 0, unless winter charging at the night tariff is set up."],
  },

  // ------------------------------------------------------------ Икономика
  "Вложено в системата": {
    bg: ["Цялата инвестиция (CAPEX) с ДДС; под нея са датите на покупките.", "Сума от записите в Настройки → CAPEX.", ""],
    en: ["The whole investment (CAPEX) incl. VAT; below are the purchase dates.", "Sum of the entries in Settings → CAPEX.", ""],
  },
  "Изплатена част от инвестицията": {
    bg: ["Каква част от вложеното вече е върната от спестения ток.", "Натрупана нетна полза / CAPEX.", "100% значи, че системата е изплатена."],
    en: ["Share of the investment already returned by the electricity saved.", "Cumulative net benefit / CAPEX.", "100% means the system has paid for itself."],
  },
  "Прогнозна окупаемост": {
    bg: ["За колко години от пускането системата ще се изплати.", "CAPEX / годишна нетна полза по сезонния профил, базов сценарий. Звездичката значи, че стойността е прогноза.", "Целта е до 12 години."],
    en: ["How many years from commissioning until the system pays for itself.", "CAPEX / annual net benefit using the seasonal profile, base scenario. The asterisk marks a forecast.", "The goal is 12 years or less."],
  },
  "Прогнозна дата на изплащане": {
    bg: ["Датата, на която натрупаната полза ще стигне вложеното; под нея са другите два сценария.", "По прогнозата за месечната полза, базов сценарий.", ""],
    en: ["The date the cumulative benefit reaches the investment; below are the other two scenarios.", "From the monthly benefit forecast, base scenario.", ""],
  },
  "Сметка преди / след PV": {
    bg: ["Средната месечна сметка за ток преди и след пускането на системата.", "По въведените фактури за ток.", ""],
    en: ["Average monthly electricity bill before and after the system was commissioned.", "From the electricity invoices entered.", ""],
  },
  "Нетна полза спрямо бизнес плана": {
    bg: ["Докъде е реалната полза спрямо очакваното в бизнес плана за същия период.", "Нетна полза / план за периода (планът е на страница Цели).", "100% и нагоре значи по план."],
    en: ["How the real benefit compares with what the business plan expected for the same period.", "Net benefit / plan for the period (the plan is on the Goals page).", "100% or more means on plan."],
  },
  "Нетна полза за периода": {
    bg: ["Колко пари е спестила системата за избрания период.", "Сметка, ако нямаше PV − реална сметка + приход от продажба − поддръжка.", ""],
    en: ["How much money the system saved in the selected period.", "Bill without PV − real bill + sales revenue − maintenance.", ""],
  },
  "Сметка, ако нямаше PV": {
    bg: ["Колко би платил за същата консумация без панели и батерия.", "Консумация × цената на тарифата (ден/нощ) с ДДС.", ""],
    en: ["What the same consumption would have cost without panels and battery.", "Consumption × the day/night tariff price incl. VAT.", ""],
  },
  "Очаквана сметка": {
    bg: ["Колко ще излезе сметката за последния приключил цикъл, преди да е дошла фактурата.", "Внос по Deye за всеки час × дневна или нощна цена от Настройки с ДДС; с въведени фактури се коригира по електромера.", "Сравни с фактурата, когато дойде; разликите за минали цикли са в таблицата на страница Икономика."],
    en: ["What the bill for the last finished billing cycle will be, before the invoice arrives.", "Deye import per hour × the day or night price from Settings incl. VAT; corrected by the meter when invoices are entered.", "Compare with the invoice when it arrives; past differences are in the table on the Economics page."],
  },
  "Текущ цикъл: натрупано досега": {
    bg: ["Сметката за ток, натрупана от началото на цикъла до сега.", "Внос по Deye за всеки час × цената на зоната с ДДС, с корекцията по фактурите, ако има.", "По-малко е по-добре; нощният ток обикновено е по-евтин."],
    en: ["The electricity bill accumulated since the start of the cycle.", "Deye import per hour × the zone price incl. VAT, with the invoice correction if there is one.", "Lower is better; night power is usually cheaper."],
  },
  "Текущ цикъл: прогноза до отчета": {
    bg: ["Очакваната сума за текущия цикъл.", "Натрупаното досега + оставащите дни, среднопретеглено: по очакваното слънце (50%), по темпото от последните 14 дни (25%) и по сезонната промяна от миналата година според фактурите (25%); част без данни отпада.", "През зимата расте с по-късите дни."],
    en: ["The expected amount for the running cycle.", "Accumulated so far + the days left, weighted: from the expected sun (50%), the pace of the last 14 days (25%) and last year's seasonal change per the invoices (25%); a part without data drops out.", "Grows in winter with shorter days."],
  },
  "Реална сметка за ток": {
    bg: ["Колко струва купеният от мрежата ток.", "Внос × цената на тарифата с ДДС; където има фактура, по електромера.", ""],
    en: ["What the electricity bought from the grid cost.", "Import × the tariff price incl. VAT; where an invoice exists, from the utility meter.", ""],
  },
  "Приход от продаден ток": {
    bg: ["Пари от продаден на мрежата ток.", "Износ × изкупна цена; без договор е 0.", ""],
    en: ["Money from electricity sold to the grid.", "Export × buy-back price; without a contract it is 0.", ""],
  },
  "Спестено, дневна / нощна тарифа": {
    bg: ["Спестените пари, разделени по тарифи.", "Разликата между сметката без PV и реалната сметка във всяка тарифа.", ""],
    en: ["Money saved, split by tariff.", "Difference between the bill without PV and the real bill in each tariff.", ""],
  },

  // ------------------------------------------------------------ Цели
  "Производство спрямо PVGIS": {
    bg: ["Колко от очакваното по PVGIS (европейската база за слънчев добив) са произвели панелите тази година.", "PV / PVGIS очакване за масивите, работили в периода.", "Над 90%; ниско значи загуби, сянка или ограничаване при пълна батерия."],
    en: ["How much of the PVGIS expectation (the EU solar yield database) the panels produced this year.", "PV / PVGIS expectation for the arrays that were running in the period.", "Above 90%; low means losses, shade or curtailment when the battery is full."],
  },
  "Пропусната енергия от пускането": {
    bg: ["Колко ток панелите са можели да произведат, но не са, защото батерията е била пълна, а износът е забранен.", "Очаквано (по облъчването от Open-Meteo) − реално PV в интервалите с пълна батерия. Това е оценка.", "При договор за продажба този ток би носил пари."],
    en: ["Electricity the panels could have produced but did not, because the battery was full and export is off.", "Expected (from Open-Meteo irradiance) − real PV in intervals with a full battery. This is an estimate.", "With a sales contract this energy would earn money."],
  },
  "Коефициент на ефективност (PR) от пускането": {
    bg: ["Каква част от слънчевата енергия, паднала върху панелите, системата превръща в ток, спрямо идеалния случай.", "PV / (облъчване в равнината на панелите × kWp). Ограничаването при пълна батерия също го сваля.", "75–85% е типично за здрава система."],
    en: ["How much of the sunlight on the panels the system turns into electricity, compared with the ideal case.", "PV / (irradiance on the panel plane × kWp). Curtailment when the battery is full also lowers it.", "75–85% is typical for a healthy system."],
  },
  "Слънчево облъчване от пускането": {
    bg: ["Колко слънчева енергия е паднала на 1 m² хоризонтална повърхност.", "Open-Meteo, по часове.", "Показва дали периодът е бил слънчев."],
    en: ["Solar energy that fell on 1 m² of horizontal surface.", "Open-Meteo, hourly.", "Shows whether the period was sunny."],
  },
  "Нетна полза спрямо плана": {
    bg: ["Докъде е реалната полза спрямо очакваното в бизнес плана.", "Нетна полза / план за същия период.", "100% и нагоре значи по план."],
    en: ["How the real benefit compares with the business plan.", "Net benefit / plan for the same period.", "100% or more means on plan."],
  },

  // ------------------------------------------------------------ Здраве
  "Цикли до момента": {
    bg: ["Колко пълни цикъла е направила батерията от пускането.", "Целия разряд / капацитета на целия пакет.", "LFP батериите обикновено са за ~6 000 цикъла."],
    en: ["How many full cycles the battery has done since commissioning.", "All discharge / capacity of the whole pack.", "LFP batteries are typically rated for ~6,000 cycles."],
  },
  "Здраве на батерията (SOH, модел)": {
    bg: ["Колко от първоначалния капацитет е останал (State of Health). Deye не дава тази стойност, затова е от модел.", "Стареене по време (по-бързо първите 18 месеца), температура, време на 100% и цикли; спрямо номинала с ~3% резерв.", "Над 90% през първите години."],
    en: ["How much of the original capacity is left (State of Health). Deye does not provide it, so it comes from a model.", "Ageing by time (faster in the first 18 months), temperature, time at 100% and cycles; vs. nominal with a ~3% reserve.", "Above 90% in the first years."],
  },
  "Загуба на капацитет, следващите 12 месеца": {
    bg: ["Колко капацитет ще загуби батерията през следващата година при сегашните условия.", "По модела за стареене.", "Под 3% на година."],
    en: ["How much capacity the battery will lose in the next year under current conditions.", "From the ageing model.", "Below 3% a year."],
  },
  "Край на живота на батерията (70%)": {
    bg: ["Годината, в която капацитетът ще падне до 70%, обичайната граница за подмяна.", "По модела за стареене при сегашните условия; отдолу е идеалният случай (25 °C, без 100%).", "Колкото по-късно, толкова по-добре."],
    en: ["The year capacity falls to 70%, the usual replacement threshold.", "From the ageing model under current conditions; below is the ideal case (25 °C, no 100%).", "The later, the better."],
  },
  "Измерен полезен капацитет": {
    bg: ["Колко kWh реално се побират в батерията, изчислено от промяната на заряда.", "Енергия / промяна на SOC при големи разреждания. BMS мащабира SOC към своя капацитет, затова не доказва износване.", ""],
    en: ["How many kWh actually fit in the battery, estimated from the change in charge.", "Energy / change in SOC over large discharges. The BMS scales SOC to its own capacity, so this does not prove wear.", ""],
  },
  "Време на 100%, този месец": {
    bg: ["Колко часа на ден батерията стои на 100% този месец.", "Средно на ден, време със SOC ≥ 99%.", "По-малко е по-добре: дълго на 100% ускорява стареенето."],
    en: ["Hours a day the battery sits at 100% this month.", "Average per day, time with SOC ≥ 99%.", "Less is better: long periods at 100% speed up ageing."],
  },
  "Средна температура на батерията, този месец": {
    bg: ["Средната температура на батерията този месец.", "От кадрите на Deye; за дни без данни е оценка по външната температура.", "Около 25 °C е идеално; над 30 °C стареенето се ускорява."],
    en: ["Average battery temperature this month.", "From Deye's frames; for days without data estimated from outdoor temperature.", "About 25 °C is ideal; above 30 °C ageing speeds up."],
  },
  "Натоварване на батерията": {
    bg: ["Обобщена оценка колко тежки са условията за батерията този месец.", "Комбинира време на 100%, температура, дълбочина на разреждане и мощност на заряд/разряд; 0 е идеално, 100 е много тежко.", "Под 40; от 60 е проблем."],
    en: ["Overall score for how hard conditions are on the battery this month.", "Combines time at 100%, temperature, depth of discharge and charge/discharge power; 0 is ideal, 100 is very hard.", "Below 40; 60 or more is a problem."],
  },
  "Макс. температура на инвертора, този месец": {
    bg: ["Най-високата температура на радиатора на инвертора този месец.", "Максимум от кадрите на Deye (AC страна).", "До ~60 °C е нормално."],
    en: ["The highest inverter heat-sink temperature this month.", "Maximum of Deye's frames (AC side).", "Up to ~60 °C is normal."],
  },
  "Стареене от топлина": {
    bg: ["Колко по-бързо старее инверторът заради температурата, спрямо работа при еталонна температура.", "Правилото „+10 °C удвоява стареенето“ върху измерените температури.", "1× е нормално; над 1,5× помисли за охлаждане."],
    en: ["How much faster the inverter ages because of temperature, compared with the reference temperature.", "The “+10 °C doubles ageing” rule applied to the measured temperatures.", "1× is normal; above 1.5× consider cooling."],
  },
  "Очакван живот на инвертора": {
    bg: ["Колко години се очаква да издържи инверторът при сегашните температури.", "Проектният живот / фактора на стареене от топлина.", ""],
    en: ["How many years the inverter is expected to last at current temperatures.", "Design life / the heat ageing factor.", ""],
  },
  "Време на максимална мощност 15 kW": {
    bg: ["Колко часа този месец инверторът е работил на лимита си от 15 kW.", "Време с AC мощност поне 97% от 15 kW.", "Много часове значи, че панелите могат повече, отколкото инверторът пропуска."],
    en: ["Hours this month the inverter ran at its 15 kW limit.", "Time with AC power at least 97% of 15 kW.", "Many hours means the panels could deliver more than the inverter lets through."],
  },
  "Прекъсвания на мрежата": {
    bg: ["Колко пъти е спирал токът от мрежата.", "Кадри, в които и трите фази са под 50 V.", ""],
    en: ["How many times the grid supply went down.", "Frames where all three phases are below 50 V.", ""],
  },
  "Пренапрежение в мрежата (над 253 V)": {
    bg: ["Колко пъти напрежението в мрежата е било над допустимото (230 V + 10%).", "5-минутни кадри с напрежение над 253 V на някоя фаза.", "Често пренапрежение е проблем на мрежовия оператор и може да изключва инвертора."],
    en: ["How many times the grid voltage was above the limit (230 V + 10%).", "5-minute frames with voltage above 253 V on any phase.", "Frequent overvoltage is the grid operator's problem and can trip the inverter."],
  },

  // ------------------------------------------------------------ Качество на данните
  "Пълнота на данните": {
    bg: ["Каква част от времето в периода има данни.", "Време, покрито с 5-минутни кадри / цялото време.", "Близо до 100%."],
    en: ["Share of the period covered by data.", "Time covered by 5-minute frames / the whole period.", "Close to 100%."],
  },
  "Интервали с оценено PV": {
    bg: ["5-минутни интервали, в които Deye е показал замръзнала PV мощност и тя е изчислена от баланса.", "PV = товар + заряд − разряд − внос + износ.", "Колкото по-малко, толкова по-добре."],
    en: ["5-minute intervals where Deye showed frozen PV power and it was computed from the balance.", "PV = load + charge − discharge − import + export.", "The fewer, the better."],
  },
  "Последен кадър на станцията": {
    bg: ["Преди колко минути е последният запис от станцията в Deye Cloud.", "Сега − времето на последния кадър.", "Под 15 мин; над 45 мин значи, че нещо е спряло."],
    en: ["How many minutes ago the last station record from Deye Cloud is.", "Now − time of the last frame.", "Below 15 min; above 45 min means something has stopped."],
  },
  "Последен кадър на инвертора": {
    bg: ["Преди колко минути е последният запис от инвертора.", "Сега − времето на последния кадър.", "Под 15 мин; над 45 мин значи, че нещо е спряло."],
    en: ["How many minutes ago the last inverter record is.", "Now − time of the last frame.", "Below 15 min; above 45 min means something has stopped."],
  },
  "Невъзможни стойности": {
    bg: ["Записи с физически невъзможни стойности, които не се ползват в сметките.", "SOC извън 0–100%, отрицателен товар или PV над 200 W нощем.", "0."],
    en: ["Records with physically impossible values, left out of the calculations.", "SOC outside 0–100%, negative load or PV above 200 W at night.", "0."],
  },

  // ------------------------------------------------------------ Настройки
  "Фактури": {
    bg: ["Колко фактури за ток са въведени и за какъв период.", "", "Без пропуски между периодите."],
    en: ["How many electricity invoices are entered and for which period.", "", "No gaps between the periods."],
  },
  "Средна сметка преди PV": {
    bg: ["Средната месечна сметка преди системата.", "По последните фактури преди пускането.", ""],
    en: ["Average monthly bill before the system.", "From the last invoices before commissioning.", ""],
  },
  "Средна сметка с PV": {
    bg: ["Средната месечна сметка след пускането на системата.", "По фактурите след пускането.", ""],
    en: ["Average monthly bill after the system was commissioned.", "From the invoices after commissioning.", ""],
  },
  "Липсващи периоди": {
    bg: ["Периоди без фактура между първата и последната.", "", "0; липсващите се въвеждат от бутона „Въведи“."],
    en: ["Periods without an invoice between the first and the last one.", "", "0; missing ones are entered with the “Enter” button."],
  },
};

// German, by the same key and in the same order as above (checked by the owner)
(function () {
  const DE = {
 "PV производство": [
  "Von den Modulen im gewählten Zeitraum erzeugte Energie.",
  "Summe der Modulleistung über 5-Minuten-Intervalle von Deye.",
  "Vergleiche mit „Produktion vs. PVGIS“ auf der Seite Ziele."
 ],
 "Консумация на дома": [
  "Der gesamte Strom, den das Haus verbraucht hat, egal woher: Module, Batterie oder Netz.",
  "Summe der Last über 5-Minuten-Intervalle. Wo eine Rechnung mehr zeigt, als Deye gemessen hat, wird die Differenz addiert.",
  "Große Verbraucher (E-Auto, Warmwasserbereiter, Wärmepumpe) treiben ihn."
 ],
 "Импорт от мрежата": [
  "Aus dem Netz gekaufter Strom.",
  "Von Deye; wo es eine Rechnung gibt, wird der Stromzähler verwendet.",
  "Je niedriger, desto besser."
 ],
 "Заряд на батерията": [
  "In die Batterie geladene Energie, meist aus dem Überschuss der Module.",
  "Summe der Ladeleistung über 5-Minuten-Intervalle.",
  ""
 ],
 "Разряд на батерията": [
  "Energie, die die Batterie ans Haus abgegeben hat, meist abends und nachts.",
  "Summe der Entladeleistung über 5-Minuten-Intervalle.",
  "Je mehr, desto weniger Strom wird nachts gekauft."
 ],
 "Нетна полза за деня": [
  "Wie viel Geld die Anlage am gewählten Tag gespart hat.",
  "Die Rechnung ohne PV minus die tatsächliche Rechnung, zu den Tag-/Nachttarifen inkl. MwSt.",
  "Über 0 € heißt, die Anlage zahlt sich aus."
 ],
 "Добив на kWp (специфичен)": [
  "Wie viele kWh jedes installierte Kilowatt erzeugt hat, damit Zeiträume mit unterschiedlicher Modulzahl fair vergleichbar sind.",
  "PV-Produktion / installierte kWp für jeden Tag (aus den datierten Moduleinträgen).",
  "Vergleiche mit PVGIS für deinen Standort auf der Seite Ziele (Mitteleuropa ~1.000–1.400 kWh/kWp pro Jahr)."
 ],
 "Пикова PV мощност": [
  "Die höchste Leistung der Module im Zeitraum.",
  "Maximum der 5-Minuten-Momentaufnahmen von Deye.",
  "Sie kann die Grenze des Wechselrichters nicht überschreiten."
 ],
 "Покрив, специфичен добив": [
  "Ertrag pro kWp des ersten Feldes (MPPT1).",
  "PV1-Energie / kWp des Feldes aus den Einstellungen; nur Tage mit String-Daten.",
  "Das Feld mit weniger Schatten und besserer Ausrichtung sollte höher liegen."
 ],
 "Навес, специфичен добив": [
  "Ertrag pro kWp des zweiten Feldes (MPPT2).",
  "PV2-Energie / kWp des Feldes aus den Einstellungen; nur Tage mit String-Daten.",
  "Eine Lücke über 10–15% bei ähnlicher Ausrichtung deutet auf Schatten, Schmutz oder einen Fehler."
 ],
 "Инвертор, макс. температура": [
  "Die höchste Temperatur des Wechselrichter-Kühlkörpers (AC-Seite).",
  "Maximum der Deye-Momentaufnahmen; die API liefert keine DC-Temperatur.",
  "Bis ~60 °C ist normal; über 70 °C reduziert der Wechselrichter die Leistung."
 ],
 "Наличност на данните": [
  "Anteil der Zeit mit Daten vom Wechselrichter. Ein niedriger Wert bedeutet eine verlorene Verbindung, nicht unbedingt einen gestoppten Wechselrichter.",
  "Von 5-Minuten-Momentaufnahmen abgedeckte Zeit / gesamter Zeitraum.",
  "Nahe 100%."
 ],
 "Аларми на инвертора": [
  "Anzahl der Wechselrichter-Alarme seit Beginn.",
  "Der Collector liest sie einmal pro Stunde von Deye (/device/alertList).",
  "Erklärung, Ursachen und was zu prüfen ist, stehen für jeden auf der Seite Gesundheit."
 ],
 "Заряд мин. / макс. (SOC)": [
  "Der niedrigste und höchste Ladestand der Batterie im Zeitraum (SOC, % der Kapazität). Das ist gemessen, nicht die Einstellung.",
  "Minimum und Maximum der 5-Minuten-Momentaufnahmen; unter der Zahl stehen der Tag des Minimums und ob es unter dem damals eingestellten Mindest-SOC lag.",
  "Das Minimum ist meist die Einstellung; niedriger ist eine Ausnahme (z. B. während Module oder Einstellungen geändert wurden). Häufig 100% beschleunigt die Alterung."
 ],
 "Пълни цикли за периода": [
  "Wie oft die Batterie vollständig entladen wurde, alle Teilentladungen zusammengezählt.",
  "Gesamte Entladung im Zeitraum / Kapazität des ganzen Speichers am Ende des Zeitraums, wie in Übersicht und Gesundheit.",
  "LFP-Batterien sind typisch für ~6.000 Zyklen ausgelegt; ~150 pro Jahr sind eine geringe Belastung."
 ],
 "Отдадено / заредено": [
  "Energie, die die Batterie abgegeben und aufgenommen hat.",
  "Summen über 5-Minuten-Intervalle.",
  ""
 ],
 "Ефективност на батерията": [
  "Wie viel der geladenen Energie die Batterie zurückgibt; der Rest geht beim Laden und Entladen verloren.",
  "Entladung / Ladung im Zeitraum. Bei kurzen Zeiträumen beeinflusst durch den Unterschied im Ladestand am Anfang und Ende.",
  "Über 90% ist gut für eine LFP-Batterie."
 ],
 "Време на пълна батерия": [
  "Stunden pro Tag, die die Batterie bei 100% steht. Dann geht der Überschuss der Module verloren (Nulleinspeisung).",
  "Mittel pro Tag, Zeit mit SOC ≥ 99%.",
  "Weniger ist besser für die Batterie und bedeutet weniger verschwendete Energie."
 ],
 "Време на минимума": [
  "Stunden pro Tag, in denen die Batterie leer ist: beim Mindest-SOC aus den Einstellungen oder darunter.",
  "Mittel pro Tag mit SOC-Daten, Zeit mit SOC ≤ dem an jedem Tag gültigen Mindest-SOC (Einstellungen → Batterie); unter der Zahl stehen die Einstellungen für den Zeitraum.",
  "Wenige Stunden: Die Batterie reicht durch die Nacht. Viele Stunden: Das Haus läuft aus dem Netz, ein größerer Speicher oder weniger Nachtlast würde helfen."
 ],
 "Батерията се пълни около": [
  "Die typische Uhrzeit, zu der die Batterie 100% erreicht. Danach geht der Überschuss der Module verloren.",
  "Median des ersten Zeitpunkts mit SOC ≥ 99%, nur an Tagen, an denen sie voll wurde.",
  "Je später, desto weniger geht verloren."
 ],
 "Нощта от батерията": [
  "Anteil des Nachtstroms, der aus der Batterie statt aus dem Netz kommt.",
  "Entladung im Nachttarif / Verbrauch im Nachttarif.",
  "Das Ziel steht auf der Seite Ziele; nächtliches Laden eines E-Autos drückt den Wert."
 ],
 "Макс. температура на батерията": [
  "Die höchste Batterietemperatur; darunter die Gradstunden über 35 °C.",
  "Maximum der Deye-Momentaufnahmen.",
  "Unter 35 °C; darüber altert die Batterie schneller."
 ],
 "Внос от мрежата": [
  "Im Zeitraum aus dem Netz gekaufter Strom und die höchste Bezugsleistung.",
  "Von Deye; wo es eine Rechnung gibt, vom Stromzähler.",
  "Je niedriger, desto besser."
 ],
 "Внос дневна / нощна тарифа": [
  "Gekaufter Strom nach Tarif aufgeteilt. Nachts ist er billiger.",
  "Nach den Zeiten des Nachttarifs aus der Ersteinrichtung.",
  "Besser mehr nachts als tagsüber."
 ],
 "Износ към мрежата": [
  "Ins Netz eingespeister Strom.",
  "Bei Nulleinspeisung ist er fast 0; der Überschuss geht verloren.",
  "Mit einem Verkaufsvertrag würde er Geld bringen."
 ],
 "Ползвано направо от панелите": [
  "Strom von den Modulen, den das Haus sofort verbraucht hat, ohne Umweg über die Batterie.",
  "PV − Ladung aus PV − Einspeisung, je 5-Minuten-Intervall.",
  "Das ist der billigste Strom: keine Batterieverluste."
 ],
 "Самозадоволяване (без мрежа)": [
  "Anteil des Hausverbrauchs, der ohne Netz gedeckt wird, durch Module und Batterie.",
  "(Verbrauch − Bezug) / Verbrauch.",
  "Das Ziel steht auf der Seite Ziele."
 ],
 "Самопотребление (ползвано у дома)": [
  "Anteil des erzeugten Stroms, der im Haus genutzt wird (direkt oder über die Batterie) statt eingespeist.",
  "(PV − Einspeisung) / PV. Bei Nulleinspeisung fast 100%; Energie, die wegen voller Batterie verloren geht, erscheint unter „Verpasste Energie“, nicht hier.",
  ""
 ],
 "Нощно покритие от батерията": [
  "Anteil des Nachtstroms, der aus der Batterie statt aus dem Netz kommt.",
  "Entladung im Nachttarif / Verbrauch im Nachttarif.",
  "Das Ziel steht auf der Seite Ziele; nächtliches Laden eines E-Autos drückt den Wert."
 ],
 "Заряд на батерията от мрежата": [
  "In die Batterie geladener Netzstrom.",
  "Ladung über der PV-Leistung in denselben 5 Minuten.",
  "Normalerweise nahe 0, außer Winterladung zum Nachttarif ist eingerichtet."
 ],
 "Вложено в системата": [
  "Die gesamte Investition (CAPEX) inkl. MwSt.; darunter die Kaufdaten.",
  "Summe der Einträge in Einstellungen → CAPEX.",
  ""
 ],
 "Изплатена част от инвестицията": [
  "Anteil der Investition, der durch eingesparten Strom bereits zurückgeflossen ist.",
  "Kumulierter Nettonutzen / CAPEX.",
  "100% heißt, die Anlage hat sich bezahlt gemacht."
 ],
 "Прогнозна окупаемост": [
  "Wie viele Jahre ab Inbetriebnahme, bis sich die Anlage bezahlt macht.",
  "CAPEX / jährlicher Nettonutzen aus dem saisonalen Profil, Basisszenario. Das Sternchen markiert eine Prognose.",
  "Das Ziel steht auf der Seite Ziele."
 ],
 "Прогнозна дата на изплащане": [
  "Das Datum, an dem der kumulierte Nutzen die Investition erreicht; darunter die anderen beiden Szenarien.",
  "Aus der Prognose des monatlichen Nutzens, Basisszenario.",
  ""
 ],
 "Сметка преди / след PV": [
  "Mittlere monatliche Stromrechnung vor und nach der Inbetriebnahme der Anlage.",
  "Aus den erfassten Stromrechnungen.",
  ""
 ],
 "Нетна полза спрямо бизнес плана": [
  "Wie der tatsächliche Nutzen im Vergleich zu dem steht, was der Businessplan für denselben Zeitraum erwartet hat.",
  "Nettonutzen / Plan für den Zeitraum (der Plan steht auf der Seite Ziele).",
  "100% oder mehr heißt planmäßig."
 ],
 "Нетна полза за периода": [
  "Wie viel Geld die Anlage im gewählten Zeitraum gespart hat.",
  "Rechnung ohne PV − tatsächliche Rechnung + Verkaufserlös − Wartung.",
  ""
 ],
 "Сметка, ако нямаше PV": [
  "Was derselbe Verbrauch ohne Module und Batterie gekostet hätte.",
  "Verbrauch × Preis des Tag-/Nachttarifs inkl. MwSt.",
  ""
 ],
 "Очаквана сметка": [
  "Wie hoch die Rechnung für den letzten abgeschlossenen Abrechnungszyklus sein wird, bevor die Rechnung kommt.",
  "Deye-Bezug pro Stunde × Tag- oder Nachtpreis aus den Einstellungen inkl. MwSt.; über den Zähler korrigiert, wenn Rechnungen erfasst sind.",
  "Vergleiche mit der Rechnung, wenn sie kommt; frühere Abweichungen stehen in der Tabelle auf der Seite Wirtschaftlichkeit."
 ],
 "Текущ цикъл: натрупано досега": [
  "Die seit Beginn des Zyklus aufgelaufene Stromrechnung.",
  "Deye-Bezug pro Stunde × Zonenpreis inkl. MwSt., mit der Rechnungskorrektur, falls vorhanden.",
  "Niedriger ist besser; Nachtstrom ist meist billiger."
 ],
 "Текущ цикъл: прогноза до отчета": [
  "Der erwartete Betrag für den laufenden Zyklus.",
  "Bisher aufgelaufen + die restlichen Tage, gewichtet: aus der erwarteten Sonne (50%), dem Tempo der letzten 14 Tage (25%) und der saisonalen Veränderung des Vorjahres laut Rechnungen (25%); ein Teil ohne Daten entfällt.",
  "Steigt im Winter mit kürzeren Tagen."
 ],
 "Реална сметка за ток": [
  "Was der aus dem Netz gekaufte Strom gekostet hat.",
  "Bezug × Tarifpreis inkl. MwSt.; wo es eine Rechnung gibt, vom Stromzähler.",
  ""
 ],
 "Приход от продаден ток": [
  "Geld aus ins Netz verkauftem Strom.",
  "Einspeisung × Einspeisevergütung; ohne Vertrag ist es 0.",
  ""
 ],
 "Спестено, дневна / нощна тарифа": [
  "Gespartes Geld, nach Tarif aufgeteilt.",
  "Differenz zwischen der Rechnung ohne PV und der tatsächlichen Rechnung in jedem Tarif.",
  ""
 ],
 "Производство спрямо PVGIS": [
  "Wie viel der PVGIS-Erwartung (die EU-Datenbank für Solarerträge) die Module dieses Jahr erzeugt haben.",
  "PV / PVGIS-Erwartung für die im Zeitraum laufenden Felder.",
  "Über 90%; niedrig bedeutet Verluste, Schatten oder Abregelung bei voller Batterie."
 ],
 "Пропусната енергия от пускането": [
  "Strom, den die Module hätten erzeugen können, aber nicht erzeugt haben, weil die Batterie voll und die Einspeisung aus war.",
  "Erwartet (aus der Open-Meteo-Einstrahlung) − tatsächliche PV in Intervallen mit voller Batterie. Das ist eine Schätzung.",
  "Mit einem Verkaufsvertrag würde diese Energie Geld bringen."
 ],
 "Коефициент на ефективност (PR) от пускането": [
  "Wie viel des Sonnenlichts auf den Modulen die Anlage im Vergleich zum Idealfall in Strom umwandelt.",
  "PV / (Einstrahlung auf die Modulebene × kWp). Abregelung bei voller Batterie senkt den Wert ebenfalls.",
  "75–85% ist typisch für eine gesunde Anlage."
 ],
 "Слънчево облъчване от пускането": [
  "Sonnenenergie, die auf 1 m² horizontaler Fläche gefallen ist.",
  "Open-Meteo, stündlich.",
  "Zeigt, ob der Zeitraum sonnig war."
 ],
 "Нетна полза спрямо плана": [
  "Wie der tatsächliche Nutzen im Vergleich zum Businessplan steht.",
  "Nettonutzen / Plan für denselben Zeitraum.",
  "100% oder mehr heißt planmäßig."
 ],
 "Цикли до момента": [
  "Wie viele Vollzyklen die Batterie seit Inbetriebnahme gemacht hat.",
  "Gesamte Entladung / Kapazität des ganzen Speichers.",
  "LFP-Batterien sind typisch für ~6.000 Zyklen ausgelegt."
 ],
 "Здраве на батерията (SOH, модел)": [
  "Wie viel der ursprünglichen Kapazität übrig ist (State of Health). Deye liefert ihn nicht, daher kommt er aus einem Modell.",
  "Alterung durch Zeit (schneller in den ersten 18 Monaten), Temperatur, Zeit bei 100% und Zyklen; vs. Nennkapazität mit ~3% Reserve.",
  "Über 90% in den ersten Jahren."
 ],
 "Загуба на капацитет, следващите 12 месеца": [
  "Wie viel Kapazität die Batterie im nächsten Jahr unter den aktuellen Bedingungen verlieren wird.",
  "Aus dem Alterungsmodell.",
  "Unter 3% pro Jahr."
 ],
 "Край на живота на батерията (70%)": [
  "Das Jahr, in dem die Kapazität auf 70% fällt, die übliche Austauschschwelle.",
  "Aus dem Alterungsmodell unter den aktuellen Bedingungen; darunter der Idealfall (25 °C, kein 100%).",
  "Je später, desto besser."
 ],
 "Измерен полезен капацитет": [
  "Wie viele kWh tatsächlich in die Batterie passen, geschätzt aus der Änderung des Ladestands.",
  "Energie / Änderung des SOC bei großen Entladungen. Das BMS skaliert den SOC auf seine eigene Kapazität, daher beweist das keinen Verschleiß.",
  ""
 ],
 "Време на 100%, този месец": [
  "Stunden pro Tag, die die Batterie in diesem Monat bei 100% steht.",
  "Mittel pro Tag, Zeit mit SOC ≥ 99%.",
  "Weniger ist besser: Lange Phasen bei 100% beschleunigen die Alterung."
 ],
 "Средна температура на батерията, този месец": [
  "Mittlere Batterietemperatur in diesem Monat.",
  "Aus den Deye-Momentaufnahmen; für Tage ohne Daten aus der Außentemperatur geschätzt.",
  "Etwa 25 °C ist ideal; über 30 °C beschleunigt sich die Alterung."
 ],
 "Натоварване на батерията": [
  "Gesamtbewertung, wie hart die Bedingungen für die Batterie in diesem Monat sind.",
  "Kombiniert Zeit bei 100%, Temperatur, Entladetiefe und Lade-/Entladeleistung; 0 ist ideal, 100 sehr hart.",
  "Unter 40; 60 oder mehr ist ein Problem."
 ],
 "Макс. температура на инвертора, този месец": [
  "Die höchste Temperatur des Wechselrichter-Kühlkörpers in diesem Monat.",
  "Maximum der Deye-Momentaufnahmen (AC-Seite).",
  "Bis ~60 °C ist normal."
 ],
 "Стареене от топлина": [
  "Wie viel schneller der Wechselrichter durch die Temperatur altert, verglichen mit der Referenztemperatur.",
  "Die Regel „+10 °C verdoppelt die Alterung“, angewendet auf die gemessenen Temperaturen.",
  "1× ist normal; über 1,5× Kühlung erwägen."
 ],
 "Очакван живот на инвертора": [
  "Wie viele Jahre der Wechselrichter bei den aktuellen Temperaturen voraussichtlich hält.",
  "Auslegungslebensdauer / Faktor der Wärmealterung.",
  ""
 ],
 "Време на максимална мощност 15 kW": [
  "Stunden in diesem Monat, in denen der Wechselrichter an seiner Leistungsgrenze lief.",
  "Zeit mit AC-Leistung von mindestens 97% der Nennleistung.",
  "Viele Stunden heißt, die Module könnten mehr liefern, als der Wechselrichter durchlässt."
 ],
 "Прекъсвания на мрежата": [
  "Wie oft die Netzversorgung ausgefallen ist.",
  "Momentaufnahmen, in denen alle drei Phasen unter 50 V liegen.",
  ""
 ],
 "Пренапрежение в мрежата (над 253 V)": [
  "Wie oft die Netzspannung über der Grenze lag (230 V + 10%).",
  "5-Minuten-Momentaufnahmen mit Spannung über 253 V an einer Phase.",
  "Häufige Überspannung ist ein Problem des Netzbetreibers und kann den Wechselrichter auslösen."
 ],
 "Пълнота на данните": [
  "Anteil des Zeitraums, der von Daten abgedeckt ist.",
  "Von 5-Minuten-Momentaufnahmen abgedeckte Zeit / gesamter Zeitraum.",
  "Nahe 100%."
 ],
 "Интервали с оценено PV": [
  "5-Minuten-Intervalle, in denen Deye eingefrorene PV-Leistung zeigte und sie aus der Bilanz berechnet wurde.",
  "PV = Last + Ladung − Entladung − Bezug + Einspeisung.",
  "Je weniger, desto besser."
 ],
 "Последен кадър на станцията": [
  "Vor wie vielen Minuten der letzte Stationseintrag aus der Deye Cloud kam.",
  "Jetzt − Zeit der letzten Momentaufnahme.",
  "Unter 15 min; über 45 min heißt, etwas ist stehen geblieben."
 ],
 "Последен кадър на инвертора": [
  "Vor wie vielen Minuten der letzte Wechselrichtereintrag kam.",
  "Jetzt − Zeit der letzten Momentaufnahme.",
  "Unter 15 min; über 45 min heißt, etwas ist stehen geblieben."
 ],
 "Невъзможни стойности": [
  "Einträge mit physikalisch unmöglichen Werten, die aus den Berechnungen herausgenommen werden.",
  "SOC außerhalb 0–100%, negative Last oder PV über 200 W nachts.",
  "0."
 ],
 "Фактури": [
  "Wie viele Stromrechnungen erfasst sind und für welchen Zeitraum.",
  "",
  "Keine Lücken zwischen den Zeiträumen."
 ],
 "Средна сметка преди PV": [
  "Mittlere Monatsrechnung vor der Anlage.",
  "Aus den letzten Rechnungen vor der Inbetriebnahme.",
  ""
 ],
 "Средна сметка с PV": [
  "Mittlere Monatsrechnung nach der Inbetriebnahme der Anlage.",
  "Aus den Rechnungen nach der Inbetriebnahme.",
  ""
 ],
 "Липсващи периоди": [
  "Zeiträume ohne Rechnung zwischen der ersten und der letzten.",
  "",
  "0; fehlende werden mit der Schaltfläche „Eingeben“ erfasst."
 ]
};
  for (const k in DE) if (window.KPI_INFO[k]) window.KPI_INFO[k].de = DE[k];
})();
