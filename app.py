import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime, timedelta
import plotly.graph_objects as go
import random

# ==================== НАСТРОЙКИ СТРАНИЦЫ ====================
st.set_page_config(page_title="☕ Coffee Stock", layout="wide", page_icon="☕")

PRIMARY_COLOR = "#6F4E37"   # кофейный
MILK_COLOR = "#4C78A8"      # молочный синий
ALERT_COLOR = "#E63946"
WARNING_COLOR = "#F4A261"
OK_COLOR = "#2A9D8F"

# Товары, динамику которых показываем на дашборде
KEY_ITEMS = ["Молоко 3.2%", "Зерно кофе Арабика"]
KEY_COLORS = {"Молоко 3.2%": MILK_COLOR, "Зерно кофе Арабика": PRIMARY_COLOR}

UNITS = ["уп", "шт", "л", "кг", "г", "мл"]
CATEGORIES = ["Продукты", "Расходники", "Другое"]

# ==================== СПРАВОЧНИК ПО УМОЛЧАНИЮ ====================
# (название, категория, единица измерения, минимальный порог, начальный остаток)
SEED_ITEMS = [
    ("Зерно кофе Арабика", "Продукты", "уп", 2, 5),
    ("Молоко 3.2%", "Продукты", "л", 5, 7),
    ("Молоко миндальное", "Продукты", "л", 1, 2),
    ("Молоко кокосовое", "Продукты", "л", 1, 3),
    ("Молоко банановое", "Продукты", "л", 1, 4),
    ("Сахар", "Продукты", "кг", 1, 3),
    ("Сироп ваниль", "Продукты", "шт", 0.5, 1),
    ("Сироп карамель", "Продукты", "шт", 0.5, 1.5),
    ("Сироп фундук", "Продукты", "шт", 0.5, 0.5),
    ("Арахис дробленный", "Продукты", "шт", 1, 3),
    ("Пекан", "Продукты", "шт", 1, 2),
    ("Маршмеллоу", "Продукты", "уп", 1, 2),
    ("Какао-порошок", "Продукты", "уп", 1, 3),
    ("Стаканчики 200 мл", "Расходники", "уп", 1, 2),
    ("Стаканчики 300 мл", "Расходники", "уп", 2, 3),
    ("Стаканчики 500 мл", "Расходники", "уп", 2, 2),
    ("Крышки 200 мл", "Расходники", "уп", 1, 2),
    ("Крышки 300 мл", "Расходники", "уп", 3, 2),
    ("Трубочки", "Расходники", "уп", 1, 2),
    ("Салфетки", "Расходники", "уп", 3, 5),
    ("Полотенца бумажные", "Расходники", "уп", 2, 2),
    ("Перчатки", "Расходники", "уп", 1, 2),
    ("Моющее средство", "Расходники", "л", 1, 3),
    ("Мешки для мусора", "Расходники", "уп", 1, 3),
]

# ==================== БАЗА ДАННЫХ ====================
@st.cache_resource
def get_connection():
    return sqlite3.connect("coffee_stock.db", check_same_thread=False)


def seed_items(conn):
    now = datetime.now().isoformat()
    conn.executemany(
        "INSERT OR IGNORE INTO items "
        "(name, category, unit, min_threshold, current_stock, created_at) VALUES (?,?,?,?,?,?)",
        [(n, c, u, t, s, now) for n, c, u, t, s in SEED_ITEMS],
    )
    conn.commit()


def seed_demo_transactions(conn):
    """Генерирует фейковую историю операций за последние 14 дней для графика"""
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM transactions")
    if c.fetchone()[0] > 0:
        return  # История уже есть, не дублируем

    df = pd.read_sql_query("SELECT id, name FROM items", conn)
    if df.empty:
        return

    milk_row = df[df['name'] == 'Молоко 3.2%']
    coffee_row = df[df['name'] == 'Зерно кофе Арабика']

    if milk_row.empty or coffee_row.empty:
        return

    # Явно конвертируем в Python int (не numpy) — иначе SQLite в облаке ругается
    milk_id = int(milk_row['id'].values[0])
    coffee_id = int(coffee_row['id'].values[0])

    now = datetime.now()
    for i in range(14, 0, -1):
        date = (now - timedelta(days=i)).replace(hour=10, minute=0, second=0).isoformat()

        # Расход
        milk_qty = float(random.choice([6.0, 7.0, 8.0, 9.0]))
        coffee_qty = float(random.choice([0.0, 1.0, 2.0]))

        conn.execute("INSERT INTO transactions (item_id, type, quantity, note, date) VALUES (?,?,?,?,?)",
                     (milk_id, 'out', milk_qty, 'Демо расход', date))
        conn.execute("INSERT INTO transactions (item_id, type, quantity, note, date) VALUES (?,?,?,?,?)",
                     (coffee_id, 'out', coffee_qty, 'Демо расход', date))

        # Поставки (молоко - через день, кофе - через 5-7 дней)
        if i % 2 == 0:
            conn.execute("INSERT INTO transactions (item_id, type, quantity, note, date) VALUES (?,?,?,?,?)",
                         (milk_id, 'in', 12.0, 'Демо поставка', date))
        if i % 5 == 0:
            conn.execute("INSERT INTO transactions (item_id, type, quantity, note, date) VALUES (?,?,?,?,?)",
                         (coffee_id, 'in', 3.0, 'Демо поставка', date))
    conn.commit()


def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            category TEXT,
            unit TEXT,
            min_threshold REAL,
            current_stock REAL,
            created_at TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER,
            type TEXT,
            quantity REAL,
            note TEXT,
            date TEXT,
            FOREIGN KEY(item_id) REFERENCES items(id)
        )
    """)
    conn.commit()

    c.execute("SELECT COUNT(*) FROM items")
    if c.fetchone()[0] == 0:
        seed_items(conn)

    # Всегда пытаемся заполнить демо-данными, если таблица транзакций пуста
    seed_demo_transactions(conn)

    return conn


# ==================== ФОРМАТИРОВАНИЕ ЧИСЕЛ ====================
def is_syrup(name) -> bool:
    """Сиропы учитываем с шагом 0.5 (бутылка может быть начата)"""
    return "сироп" in str(name).lower()


def step_for(name):
    return 0.5 if is_syrup(name) else 1.0


def input_format(name):
    return "%.1f" if is_syrup(name) else "%d"


def fmt_qty(value, name) -> str:
    """Красивый вывод: целые без хвостов, сиропы — 0.5 / 1.5"""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return "—"
    if is_syrup(name):
        return f"{value:g}"
    return str(int(round(value)))


def fmt_stock(value, name, unit) -> str:
    return f"{fmt_qty(value, name)} {unit}"


def get_status(stock, threshold):
    if stock == 0:
        return "🚫 В стоп-листе"
    elif stock < threshold:
        return "🔴 Критично"
    elif stock == threshold:
        return "🟡 Пора заказывать"
    return "🟢 OK"


def get_days_left(conn, item_id, window=14):
    """На сколько дней хватит остатка при среднем расходе за последние N дней"""
    df = pd.read_sql_query(
        "SELECT quantity FROM transactions "
        "WHERE item_id=? AND type='out' AND date>=?",
        conn,
        params=(item_id, (datetime.now() - timedelta(days=window)).isoformat()),
    )
    if df.empty:
        return None
    avg_daily = df["quantity"].sum() / window
    if avg_daily <= 0:
        return None
    stock = pd.read_sql_query(
        "SELECT current_stock FROM items WHERE id=?", conn, params=(item_id,)
    ).iloc[0, 0]
    return round(stock / avg_daily, 1)


# ==================== ЗАПУСК ====================
conn = init_db()

st.markdown(f"""
<style>
    .main-header {{ color: {PRIMARY_COLOR}; font-weight: 700; }}
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-header">☕ Coffee Stock Manager</h1>', unsafe_allow_html=True)
st.markdown("*Учёт остатков, алерты и аналитика для кофейни*")

menu = st.sidebar.radio(
    "Меню",
    ["📊 Дашборд", "📦 Остатки", "➕ Приход / Расход", "⚙️ Настройки товаров"],
)

# ==================== ДАШБОРД ====================
if menu == "📊 Дашборд":
    df = pd.read_sql_query("SELECT * FROM items", conn)
    df["status"] = df.apply(lambda r: get_status(r["current_stock"], r["min_threshold"]), axis=1)
    df["days_left"] = df["id"].apply(lambda x: get_days_left(conn, x))

    # ---------- KPI ----------
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Всего позиций", len(df))
    col2.metric("🚫 В стопе", int((df["status"] == "🚫 В стоп-листе").sum()))
    col3.metric("🔴 Критично", int((df["status"] == "🔴 Критично").sum()))
    col4.metric("🟡 Пора заказывать", int((df["status"] == "🟡 Пора заказывать").sum()))

    st.markdown("---")

    # ---------- Блок "В стоп-листе" ----------
    out_of_stock = df[df["status"] == "🚫 В стоп-листе"]
    if not out_of_stock.empty:
        st.subheader("🚫 В кофейне закончились:")
        for _, row in out_of_stock.iterrows():
            st.error(f"**{row['name']}** — 0 {row['unit']}")
        st.markdown("---")

    # ---------- Алерты (критично + пора заказывать) ----------
    alerts = df[df["status"].isin(["🔴 Критично", "🟡 Пора заказывать"])].copy()
    if not alerts.empty:
        st.subheader("⚠️ Требуют внимания")
        
        # Добавляем приоритет статуса для сортировки
        status_priority = {"🔴 Критично": 0, "🟡 Пора заказывать": 1}
        alerts["priority"] = alerts["status"].map(status_priority)
        
        # Сортируем: сначала критичные (priority=0), потом желтые (priority=1)
        # Внутри каждого статуса — по возрастанию остатка (самые проблемные сверху)
        alerts = alerts.sort_values(["priority", "current_stock"], ascending=[True, True])
        
        for _, row in alerts.iterrows():
            msg = (
                f"**{row['name']}** — осталось "
                f"{fmt_stock(row['current_stock'], row['name'], row['unit'])} "
                f"(порог: {fmt_stock(row['min_threshold'], row['name'], row['unit'])})"
            )
            if row["status"] == "🔴 Критично":
                st.error("🔴 " + msg)
            else:
                st.warning("🟡 " + msg)
    else:
        st.success("🟢 Все позиции в норме — заказывать пока ничего не нужно")

    # ---------- Таблица ----------
    st.subheader("📋 Все позиции")
    display_df = pd.DataFrame({
        "Товар": df["name"],
        "Категория": df["category"],
        "Остаток": [fmt_qty(v, n) for v, n in zip(df["current_stock"], df["name"])],
        "Ед.": df["unit"],
        "Мин. порог": [fmt_qty(v, n) for v, n in zip(df["min_threshold"], df["name"])],
        "Статус": df["status"],
        "Дней хватит": df["days_left"].apply(lambda x: "—" if pd.isna(x) else f"{x:g}"),
    })
    st.dataframe(display_df, use_container_width=True, hide_index=True)

    # ---------- График: молоко и кофе ----------
    st.markdown("---")
    st.subheader("📈 Динамика расхода и поставок: молоко и кофе")

    c1, c2 = st.columns([1, 2])
    with c1:
        period = st.selectbox("Период", [7, 14, 30, 60], index=1, format_func=lambda x: f"{x} дней")
    with c2:
        show_in = st.checkbox("Показывать поставки (приход)", value=True)

    start_date = (datetime.now() - timedelta(days=period - 1)).date()
    placeholders = ",".join(["?"] * len(KEY_ITEMS))
    types = ["out", "in"] if show_in else ["out"]
    type_placeholders = ",".join(["?"] * len(types))

    df_tx = pd.read_sql_query(
        f"""
        SELECT t.date, i.name, t.quantity, t.type
        FROM transactions t
        JOIN items i ON t.item_id = i.id
        WHERE i.name IN ({placeholders})
          AND t.type IN ({type_placeholders})
          AND t.date >= ?
        ORDER BY t.date
        """,
        conn,
        params=[*KEY_ITEMS, *types, datetime.combine(start_date, datetime.min.time()).isoformat()],
    )

    if df_tx.empty:
        st.info("Пока нет операций по молоку и кофе за выбранный период."
               "Зафиксируй расход или поставку в разделе «➕ Приход / Расход» — график появится." 
               "ИЛИ: ")
        
        # Кнопка для генерации демо-данных
        if st.button("🎲 Загрузить демо-данные для просмотра"):
            seed_demo_transactions(conn)
            st.success("✅ Демо-данные загружены! График появится после обновления страницы.")
            st.rerun()
    else:
        df_tx["day"] = pd.to_datetime(df_tx["date"]).dt.normalize()
        daily = df_tx.groupby(["day", "name", "type"], as_index=False)["quantity"].sum()

        all_days = pd.date_range(start=start_date, end=datetime.now().date(), freq="D")
        type_label = {"out": "расход", "in": "поставка"}

        fig = go.Figure()
        for item in KEY_ITEMS:
            for tx_type in types:
                sub = daily[(daily["name"] == item) & (daily["type"] == tx_type)]
                series = (
                    sub.set_index("day")["quantity"].reindex(all_days, fill_value=0)
                )
                fig.add_trace(go.Scatter(
                    x=series.index,
                    y=series.values,
                    mode="lines+markers",
                    name=f"{item} — {type_label[tx_type]}",
                    line=dict(
                        color=KEY_COLORS.get(item, PRIMARY_COLOR),
                        width=2,
                        dash="solid" if tx_type == "out" else "dot",
                    ),
                    marker=dict(size=6),
                    hovertemplate="%{x|%d.%m.%Y}<br>%{y}<extra></extra>",
                ))

        fig.update_layout(
            height=420,
            xaxis_title="Дата",
            yaxis_title="Количество",
            hovermode="x unified",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
            margin=dict(l=10, r=10, t=40, b=10),
        )
        fig.update_xaxes(dtick="D1", tickformat="%d.%m")
        st.plotly_chart(fig, use_container_width=True)
        st.caption(
            "Сплошная линия — расход, пунктир — поставка. "
            "Молоко в литрах, кофе в упаковках — шкала общая, для сравнения динамики."
        )

# ==================== ОСТАТКИ ====================
elif menu == "📦 Остатки":
    df = pd.read_sql_query("SELECT * FROM items ORDER BY category, name", conn)
    df["status"] = df.apply(lambda r: get_status(r["current_stock"], r["min_threshold"]), axis=1)

    category = st.selectbox("Фильтр по категории", ["Все"] + sorted(df["category"].unique().tolist()))
    if category != "Все":
        df = df[df["category"] == category]

    show_alerts = st.checkbox("Показать только то, что требует внимания (стоп / критично / пора заказывать)")
    if show_alerts:
        df = df[df["status"] != "🟢 OK"]

    display_df = pd.DataFrame({
        "Товар": df["name"],
        "Остаток": [fmt_qty(v, n) for v, n in zip(df["current_stock"], df["name"])],
        "Ед.": df["unit"],
        "Мин. порог": [fmt_qty(v, n) for v, n in zip(df["min_threshold"], df["name"])],
        "Статус": df["status"],
    })
    st.dataframe(display_df, use_container_width=True, hide_index=True)

# ==================== ПРИХОД / РАСХОД ====================
elif menu == "➕ Приход / Расход":
    df_items = pd.read_sql_query(
        "SELECT id, name, unit, current_stock FROM items ORDER BY category, name", conn
    )

    if df_items.empty:
        st.warning("Справочник пуст. Добавь товары в разделе «⚙️ Настройки товаров».")
        st.stop()

    item_names = dict(zip(df_items["id"], df_items["name"]))
    item_units = dict(zip(df_items["id"], df_items["unit"]))
    item_stock = dict(zip(df_items["id"], df_items["current_stock"]))

    tab_in, tab_out = st.tabs(["📥 Приход (поставка)", "📤 Расход (использование)"])

    for tab, tx_type, tx_code in [(tab_in, "Приход", "in"), (tab_out, "Расход", "out")]:
        with tab:
            st.subheader("Зафиксировать операцию")

            item_id = st.selectbox(
                "Товар",
                df_items["id"].tolist(),
                format_func=lambda x: f"{item_names[x]} ({item_units[x]})",
                key=f"item_{tx_code}",
            )
            name = item_names[item_id]
            st.caption(
                f"Текущий остаток: **{fmt_stock(item_stock[item_id], name, item_units[item_id])}**"
            )

            with st.form(f"transaction_form_{tx_code}"):
                quantity = st.number_input(
                    f"Количество ({item_units[item_id]})",
                    min_value=0.0,
                    step=step_for(name),
                    format=input_format(name),
                    key=f"qty_{tx_code}",
                )
                note = st.text_input("Комментарий (опционально)", key=f"note_{tx_code}")
                submitted = st.form_submit_button("💾 Сохранить")

                if submitted:
                    if quantity <= 0:
                        st.error("Введи количество больше нуля")
                    else:
                        current = item_stock[item_id]
                        new_stock = current + quantity if tx_code == "in" else current - quantity
                        if new_stock < 0:
                            st.error(
                                f"Нельзя списать больше, чем есть в остатке "
                                f"({fmt_stock(current, name, item_units[item_id])})"
                            )
                        else:
                            c = conn.cursor()
                            c.execute("UPDATE items SET current_stock=? WHERE id=?", (new_stock, item_id))
                            c.execute(
                                "INSERT INTO transactions (item_id, type, quantity, note, date) "
                                "VALUES (?,?,?,?,?)",
                                (item_id, tx_code, quantity, note, datetime.now().isoformat()),
                            )
                            conn.commit()
                            st.success(
                                f"✅ {name}: новый остаток "
                                f"{fmt_stock(new_stock, name, item_units[item_id])}"
                            )
                            threshold = pd.read_sql_query(
                                "SELECT min_threshold FROM items WHERE id=?", conn, params=(item_id,)
                            ).iloc[0, 0]
                            if new_stock <= threshold:
                                st.warning("🟡 Остаток на уровне порога или ниже — пора заказывать!")
                            st.rerun()

    # ---------- История ----------
    st.markdown("---")
    st.subheader("📜 История операций")
    df_hist = pd.read_sql_query("""
        SELECT t.date, i.name, t.type, t.quantity, i.unit, t.note
        FROM transactions t JOIN items i ON t.item_id = i.id
        ORDER BY t.date DESC LIMIT 100
    """, conn)

    if df_hist.empty:
        st.info("Операций пока нет")
    else:
        hist = pd.DataFrame({
            "Дата": pd.to_datetime(df_hist["date"]).dt.strftime("%d.%m.%Y %H:%M"),
            "Товар": df_hist["name"],
            "Операция": df_hist["type"].map({"in": "📥 Приход", "out": "📤 Расход"}),
            "Количество": [fmt_qty(v, n) for v, n in zip(df_hist["quantity"], df_hist["name"])],
            "Ед.": df_hist["unit"],
            "Комментарий": df_hist["note"].fillna(""),
        })
        st.dataframe(hist, use_container_width=True, hide_index=True)

# ==================== НАСТРОЙКИ ТОВАРОВ ====================
elif menu == "⚙️ Настройки товаров":
    tab1, tab2, tab3 = st.tabs(["Добавить товар", "Редактировать / Удалить", "Сброс"])

    # ---------- Добавить ----------
    with tab1:
        new_name = st.text_input("Название", key="add_name")
        with st.form("add_item_form"):
            col1, col2 = st.columns(2)
            with col1:
                category = st.selectbox("Категория", CATEGORIES)
                unit = st.selectbox("Единица измерения", UNITS)
            with col2:
                min_threshold = st.number_input(
                    "Минимальный порог (для алерта)",
                    min_value=0.0, step=step_for(new_name), format=input_format(new_name),
                )
                initial_stock = st.number_input(
                    "Начальный остаток",
                    min_value=0.0, step=step_for(new_name), format=input_format(new_name),
                )

            if st.form_submit_button("➕ Добавить"):
                if not new_name.strip():
                    st.error("Введи название товара")
                else:
                    try:
                        conn.execute(
                            "INSERT INTO items "
                            "(name, category, unit, min_threshold, current_stock, created_at) "
                            "VALUES (?,?,?,?,?,?)",
                            (new_name.strip(), category, unit, min_threshold,
                             initial_stock, datetime.now().isoformat()),
                        )
                        conn.commit()
                        st.success(f"✅ Добавлено: {new_name}")
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("Такой товар уже есть!")

    # ---------- Редактировать ----------
    with tab2:
        df_items = pd.read_sql_query("SELECT * FROM items ORDER BY name", conn)
        if df_items.empty:
            st.info("Справочник пуст")
            st.stop()

        selected = st.selectbox(
            "Выберите товар",
            df_items["id"].tolist(),
            format_func=lambda x: df_items.loc[df_items["id"] == x, "name"].iloc[0],
        )
        row = df_items[df_items["id"] == selected].iloc[0]
        step = step_for(row["name"])
        fmt = input_format(row["name"])

        with st.form("edit_form"):
            edit_name = st.text_input("Название", value=row["name"])
            col1, col2 = st.columns(2)
            with col1:
                edit_category = st.selectbox(
                    "Категория", CATEGORIES,
                    index=CATEGORIES.index(row["category"]) if row["category"] in CATEGORIES else 0,
                )
                edit_unit = st.selectbox(
                    "Единица измерения", UNITS,
                    index=UNITS.index(row["unit"]) if row["unit"] in UNITS else 0,
                )
            with col2:
                edit_threshold = st.number_input(
                    "Мин. порог", value=float(row["min_threshold"]),
                    min_value=0.0, step=step, format=fmt,
                )
                edit_stock = st.number_input(
                    "Текущий остаток", value=float(row["current_stock"]),
                    min_value=0.0, step=step, format=fmt,
                )

            col_a, col_b = st.columns(2)
            with col_a:
                save = st.form_submit_button("💾 Сохранить")
            with col_b:
                delete = st.form_submit_button("🗑 Удалить")

            if save:
                conn.execute(
                    "UPDATE items SET name=?, category=?, unit=?, min_threshold=?, current_stock=? "
                    "WHERE id=?",
                    (edit_name, edit_category, edit_unit, edit_threshold, edit_stock, selected),
                )
                conn.commit()
                st.success("Сохранено")
                st.rerun()
            if delete:
                conn.execute("DELETE FROM items WHERE id=?", (selected,))
                conn.execute("DELETE FROM transactions WHERE item_id=?", (selected,))
                conn.commit()
                st.success("Удалено")
                st.rerun()

    # ---------- Сброс ----------
    with tab3:
        st.warning(
            "Сброс удалит **все товары и всю историю операций** "
            "и заполнит справочник значениями по умолчанию (включая демо-историю)."
        )
        confirm = st.checkbox("Я понимаю, что данные будут удалены")
        if st.button("🔄 Сбросить справочник к значениям по умолчанию", disabled=not confirm):
            conn.execute("DELETE FROM transactions")
            conn.execute("DELETE FROM items")
            conn.commit()
            seed_items(conn)
            seed_demo_transactions(conn)  # Пересоздаем демо-данные
            st.success("✅ Справочник сброшен к значениям по умолчанию")
            st.rerun()
