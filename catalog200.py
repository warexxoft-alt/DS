# -*- coding: utf-8 -*-
"""
catalog200.py - 200 real-life C++ practical projects.

20 project families x 10 real-life variants. Every program is generated from a tested
C++17 template and compiles warning-free with g++ -std=c++17 -Wall.
"""
from __future__ import annotations

import random
import re

# ----------------------------------------------------------------------------------------
# Catalogue plumbing
# ----------------------------------------------------------------------------------------
ARCHS: list = []


def arch(**kw):
    """Register a project family (one C++ template + 10 real-life variants)."""
    ARCHS.append(kw)


def q(s):
    """C++ string literal."""
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def qlist(items):
    return ", ".join(q(i) for i in items)


def rnd(seed):
    return random.Random(seed)


NAMES = ["Ada", "Bayo", "Chidi", "Dayo", "Efe", "Fatima", "Gbenga", "Hauwa", "Ife", "Jide",
         "Kemi", "Lola", "Musa", "Ngozi", "Obi", "Peter", "Queen", "Rita", "Sani", "Tolu",
         "Uche", "Vera", "Wale", "Yemi"]

# ========================================================================================
# 1. INVENTORY  (structs + vector + class)
# ========================================================================================
TPL_INVENTORY = r'''
#include <iostream>
#include <vector>
#include <string>
#include <iomanip>
using namespace std;

struct Item {
    string name;
    int qty;
    double price;
    int reorderLevel;
};

class Inventory {
    vector<Item> items;
public:
    void add(const Item& it) { items.push_back(it); }

    bool sell(const string& name, int n) {
        for (auto& it : items) {
            if (it.name == name) {
                if (it.qty < n) return false;
                it.qty -= n;
                return true;
            }
        }
        return false;
    }

    double totalValue() const {
        double total = 0;
        for (const auto& it : items) total += it.qty * it.price;
        return total;
    }

    void report() const {
        cout << left << setw(24) << "Item" << setw(8) << "Qty"
             << setw(12) << "Price" << "Status\n";
        cout << string(54, '-') << "\n";
        for (const auto& it : items) {
            cout << left << setw(24) << it.name << setw(8) << it.qty
                 << setw(12) << fixed << setprecision(2) << it.price
                 << (it.qty <= it.reorderLevel ? "REORDER" : "OK") << "\n";
        }
        cout << "Total stock value: NGN " << totalValue() << "\n";
    }
};

int main() {
    cout << "=== @BIZ@ ===\n";
    Inventory inv;
    vector<Item> start = {
        @ROWS@
    };
    for (const auto& it : start) inv.add(it);
    inv.report();

    cout << "\nSale of 5 x " << start[0].name << ": "
         << (inv.sell(start[0].name, 5) ? "completed" : "insufficient stock") << "\n";
    cout << "Sale of 500 x " << start[1].name << ": "
         << (inv.sell(start[1].name, 500) ? "completed" : "insufficient stock") << "\n\n";
    inv.report();
    return 0;
}
'''


def prep_inventory(v):
    _, _, names, lo, hi, seed = v
    r = rnd(seed)
    rows = [f'{{{q(n)}, {r.randint(8, 120)}, {round(r.uniform(lo, hi), 2)}, {r.randint(10, 30)}}}' for n in names]
    return dict(BIZ=v[0], ROWS=",\n        ".join(rows))


arch(
    key="inventory", category="Structs & Vectors", level="Beginner",
    concepts=["struct", "std::vector", "classes & const methods", "range-based for", "<iomanip> table formatting"],
    ds="vector<Item> of structs, wrapped by an Inventory class",
    time="O(n) per sale / report", space="O(n)",
    problem="Build a console stock-control program for the **{title}**. {desc}. The program must hold a list of products "
            "(name, quantity, unit price, reorder level), print a formatted stock report, process sales safely and flag items that need re-ordering.",
    objectives=["Model a product with a struct", "Encapsulate the list of products inside a class",
                "Reject a sale when stock is insufficient", "Compute total stock value and print an aligned report"],
    steps=["Define `Item` (name, qty, price, reorderLevel).", "Store items in `vector<Item>` inside `Inventory`.",
           "`sell()` searches the item by name, checks qty >= requested, then decrements.",
           "`report()` loops with `setw` formatting and marks qty <= reorderLevel as REORDER.",
           "`main()` loads starting stock, prints a report, sells, and prints the new report."],
    tests=["Sell exactly the remaining quantity (stock becomes 0)", "Sell more than available (must be refused)",
           "Sell an item name that does not exist", "Item sitting exactly on its reorder level"],
    pitfalls=["Comparing doubles for equality", "Forgetting `const` on read-only methods", "Negative stock after a sale"],
    ext=["Load stock from a CSV file", "Add restocking and a sales history log", "Search by partial name", "Sort the report by value"],
    real="Every shop, pharmacy, warehouse and kitchen needs stock control; this is the core logic of point-of-sale systems.",
    template=TPL_INVENTORY, prep=prep_inventory,
    variants=[
        ("Pharmacy Stock Control", "Track drug stock and flag items needing reorder",
         ["Paracetamol 500mg", "Amoxicillin 250mg", "Vitamin C", "ORS Sachets", "Malaria RDT Kit"], 50, 2500, 11),
        ("Hardware Store Inventory", "Manage building materials and low-stock alerts",
         ["Cement 50kg Bag", "Roofing Sheet", "Iron Rod 12mm", "Paint 4L", "Nails 1kg"], 800, 45000, 12),
        ("Campus Bookshop Inventory", "Monitor textbooks and stationery sales",
         ["Engineering Maths", "C++ Primer", "Exercise Book", "Scientific Calculator", "Ballpoint Pen Box"], 300, 18000, 13),
        ("Supermarket Shelf Stock", "Keep staple goods stocked and valued",
         ["Rice 5kg", "Vegetable Oil 3L", "Tomato Paste", "Spaghetti Pack", "Sugar 1kg"], 500, 12000, 14),
        ("Phone Accessories Shop", "Control fast-moving gadget accessories",
         ["USB-C Cable", "Power Bank", "Screen Guard", "Earbuds", "Phone Case"], 800, 15000, 15),
        ("Auto Spare Parts Store", "Reorder alerts for vehicle spare parts",
         ["Brake Pad Set", "Oil Filter", "Spark Plug", "Car Battery", "Fan Belt"], 1500, 65000, 16),
        ("Restaurant Kitchen Stock", "Track perishable ingredients and reorder points",
         ["Chicken (kg)", "Rice (kg)", "Palm Oil (L)", "Tomatoes (kg)", "Onions (kg)"], 400, 9000, 17),
        ("Fashion Boutique Inventory", "Value and track clothing and accessories",
         ["Ankara Fabric", "Polo Shirt", "Sneakers", "Leather Belt", "Handbag"], 2500, 40000, 18),
        ("Agro-Input Store Inventory", "Seeds, fertiliser and farm tool stock control",
         ["Maize Seed 5kg", "NPK Fertiliser", "Herbicide 1L", "Poultry Feed 25kg", "Knapsack Sprayer"], 1500, 30000, 19),
        ("Laboratory Consumables Register", "Track lab supplies for a university laboratory",
         ["Test Tubes", "Beakers 250ml", "Pipette Tips", "Ethanol 1L", "Nitrile Gloves"], 600, 22000, 20),
    ],
)

# ========================================================================================
# 2. ACCOUNT  (encapsulation + exceptions)
# ========================================================================================
TPL_BANK = r'''
#include <iostream>
#include <iomanip>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;

string money(double v) {
    ostringstream o;
    o << fixed << setprecision(2) << v;
    return o.str();
}

class Account {
    string owner;
    double balance;
    vector<string> log;
    static constexpr double MIN_BALANCE = @MINBAL@;
    static constexpr double ANNUAL_RATE = @RATE@;
    static constexpr double WITHDRAW_FEE = @FEE@;
public:
    Account(string o, double opening) : owner(move(o)), balance(opening) {
        if (opening < MIN_BALANCE) throw invalid_argument("opening deposit is below the minimum balance");
        log.push_back("OPEN     " + money(opening));
    }

    void deposit(double amt) {
        if (amt <= 0) throw invalid_argument("deposit must be positive");
        balance += amt;
        log.push_back("DEPOSIT  " + money(amt));
    }

    void withdraw(double amt) {
        if (amt <= 0) throw invalid_argument("withdrawal must be positive");
        if (balance - amt - WITHDRAW_FEE < MIN_BALANCE)
            throw runtime_error("insufficient funds (minimum balance rule)");
        balance -= amt + WITHDRAW_FEE;
        log.push_back("WITHDRAW " + money(amt) + " (fee " + money(WITHDRAW_FEE) + ")");
    }

    void addMonthlyInterest() {
        double interest = balance * ANNUAL_RATE / 12.0;
        balance += interest;
        log.push_back("INTEREST " + money(interest));
    }

    double getBalance() const { return balance; }
    const string& getOwner() const { return owner; }
    void printLog() const { for (const auto& l : log) cout << "  " << l << "\n"; }
};

int main() {
    cout << fixed << setprecision(2);
    cout << "=== @TITLE@ ===\n";
    try {
        Account acc("@OWNER@", @OPEN@);
        acc.deposit(@DEP@);
        acc.withdraw(@WDR@);
        for (int m = 0; m < 6; ++m) acc.addMonthlyInterest();
        cout << acc.getOwner() << " balance after 6 months: " << acc.getBalance() << "\n";
        cout << "Transaction log:\n";
        acc.printLog();
        cout << "Attempting to withdraw 1,000,000,000 ...\n";
        acc.withdraw(1e9);
    } catch (const invalid_argument& e) {
        cout << "Invalid input: " << e.what() << "\n";
    } catch (const runtime_error& e) {
        cout << "Transaction refused: " << e.what() << "\n";
    }

    try {
        Account bad("Test User", @MINBAL@ / 2.0 - 1);
        cout << "Unexpected: account created\n";
    } catch (const exception& e) {
        cout << "Account opening refused: " << e.what() << "\n";
    }
    return 0;
}
'''


def prep_bank(v):
    t, d, owner, op, dep, wdr, rate, minbal, fee = v
    return dict(TITLE=t, OWNER=owner, OPEN=f"{op:.1f}", DEP=f"{dep:.1f}", WDR=f"{wdr:.1f}",
                RATE=rate, MINBAL=f"{minbal:.1f}", FEE=f"{fee:.1f}")


arch(
    key="bank", category="OOP: Classes & Encapsulation", level="Beginner",
    concepts=["class & private data", "constructors", "exceptions (try/catch)", "static constexpr", "std::ostringstream"],
    ds="Account object with a vector<string> transaction log",
    time="O(1) per transaction", space="O(t) for t logged transactions",
    problem="Implement the **{title}**. {desc}. The account must enforce a minimum balance, charge a withdrawal fee, "
            "pay monthly interest and keep a transaction log. Illegal operations must be reported with exceptions.",
    objectives=["Hide the balance behind a public interface", "Validate every input and throw meaningful exceptions",
                "Apply a fee and an interest rate", "Keep an auditable transaction log"],
    steps=["Store owner, balance and log as private members.", "Validate in the constructor (opening >= minimum balance).",
           "`deposit` and `withdraw` check the amount, enforce the minimum balance (including the fee) and log.",
           "`addMonthlyInterest` adds balance x annual rate / 12.", "`main` uses try/catch to show both success and refusal paths."],
    tests=["Deposit 0 or a negative amount", "Withdraw leaving less than the minimum balance", "Open an account below the minimum",
           "Withdraw exactly down to the minimum balance"],
    pitfalls=["Updating the balance before validating", "Using `float` for money", "Catching exceptions by value (slicing)"],
    ext=["Add transfer between two accounts", "Persist the log to a file", "Add overdraft limits", "Use integer kobo/cents internally"],
    real="Banks, wallets, cooperatives and fintech apps all enforce balance rules and keep audit trails like this.",
    template=TPL_BANK, prep=prep_bank,
    variants=[
        ("Savings Account Manager", "Retail savings account with minimum balance and fees", "Chioma Eze", 50000, 20000, 15000, 0.05, 5000, 50),
        ("Microfinance Wallet", "Small-loan customer wallet with monthly interest", "Tunde Bello", 10000, 5000, 8000, 0.08, 1000, 25),
        ("Cooperative Thrift Fund", "Member thrift savings in a cooperative society", "Amina Yusuf", 100000, 25000, 40000, 0.06, 10000, 0),
        ("Mobile Money Wallet", "Phone wallet with a flat withdrawal charge", "Ibrahim Musa", 2000, 3000, 1500, 0.0, 0, 10),
        ("Student Union Savings", "Savings pot managed by a student union", "Ngozi Okafor", 20000, 10000, 5000, 0.04, 2000, 20),
        ("Fixed Deposit Account", "High-balance fixed deposit with high interest", "Emeka Obi", 500000, 100000, 50000, 0.12, 100000, 100),
        ("Church Building Fund Account", "Fund for a building project with tight controls", "Grace Harry", 200000, 150000, 120000, 0.03, 20000, 0),
        ("Market Traders Esusu Account", "Rotating savings account for market traders", "Funke Adeyemi", 30000, 12000, 9000, 0.07, 3000, 30),
        ("Pension Savings Account", "Retirement savings with long-term interest", "Samuel Ojo", 800000, 200000, 150000, 0.09, 50000, 200),
        ("Company Petty Cash Account", "Office petty cash with a float that must remain", "Office Admin", 100000, 60000, 90000, 0.0, 10000, 0),
    ][:10],
)

# ========================================================================================
# 3. GRADEBOOK  (struct + sort + lambda)
# ========================================================================================
TPL_GRADES = r'''
#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <iomanip>
using namespace std;

struct Student {
    string name;
    double ca, test, exam;
    double total = 0;
    char grade = 'F';
};

const double W_CA = @W1@, W_TEST = @W2@, W_EXAM = @W3@;

char gradeOf(double t) {
    if (t >= 70) return 'A';
    if (t >= 60) return 'B';
    if (t >= 50) return 'C';
    if (t >= 45) return 'D';
    if (t >= 40) return 'E';
    return 'F';
}

int main() {
    cout << "=== @COURSE@ : Result Processing ===\n";
    vector<Student> cls = {
        @ROWS@
    };

    double sum = 0;
    int pass = 0;
    for (auto& s : cls) {
        s.total = s.ca * W_CA + s.test * W_TEST + s.exam * W_EXAM;
        s.grade = gradeOf(s.total);
        sum += s.total;
        if (s.total >= 40) ++pass;
    }

    sort(cls.begin(), cls.end(),
         [](const Student& a, const Student& b) { return a.total > b.total; });

    cout << left << setw(6) << "Rank" << setw(10) << "Name" << setw(8) << "CA"
         << setw(8) << "Test" << setw(8) << "Exam" << setw(9) << "Total" << "Grade\n";
    cout << string(55, '-') << "\n";
    int rank = 1;
    for (const auto& s : cls) {
        cout << left << setw(6) << rank++ << setw(10) << s.name << fixed << setprecision(1)
             << setw(8) << s.ca << setw(8) << s.test << setw(8) << s.exam
             << setw(9) << s.total << s.grade << "\n";
    }

    cout << fixed << setprecision(2);
    cout << "\nClass average : " << sum / cls.size() << "\n";
    cout << "Highest score : " << cls.front().name << " (" << cls.front().total << ")\n";
    cout << "Lowest score  : " << cls.back().name << " (" << cls.back().total << ")\n";
    cout << "Pass rate     : " << 100.0 * pass / cls.size() << "%\n";
    return 0;
}
'''


def prep_grades(v):
    t, d, course, w, seed = v
    r = rnd(seed)
    pool = NAMES[:]
    r.shuffle(pool)
    rows = [f'{{{q(n)}, {round(r.uniform(35, 95), 1)}, {round(r.uniform(35, 95), 1)}, {round(r.uniform(35, 95), 1)}}}' for n in pool[:8]]
    return dict(COURSE=course, W1=w[0], W2=w[1], W3=w[2], ROWS=",\n        ".join(rows))


arch(
    key="grades", category="Arrays & Algorithms", level="Beginner",
    concepts=["struct with default member values", "weighted average", "std::sort with lambda", "conditional grading", "formatted output"],
    ds="vector<Student> sorted by total score",
    time="O(n log n) (sorting)", space="O(n)",
    problem="Write a result-processing program: **{title}**. {desc}. Each student has coursework, test and exam scores that are combined "
            "with course weights, graded A-F, ranked and summarised (average, best, worst, pass rate).",
    objectives=["Compute weighted totals", "Convert totals to letter grades", "Rank students using std::sort", "Report class statistics"],
    steps=["Hold students in a `vector<Student>`.", "Loop once: total = CA*w1 + Test*w2 + Exam*w3, assign grade, accumulate sum and pass count.",
           "Sort descending by total using a lambda comparator.", "Print the ranked table and the summary statistics."],
    tests=["All students pass", "Two students with identical totals", "Score exactly on a grade boundary (e.g. 70.0)", "Empty class (guard division by zero)"],
    pitfalls=["Integer division in averages", "Weights that do not add up to 1", "Sorting ascending by mistake"],
    ext=["Read scores from a file", "Add GPA calculation", "Plot distribution as a text histogram", "Support several courses per student"],
    real="Universities, schools and training centres compute and publish results with exactly this logic.",
    template=TPL_GRADES, prep=prep_grades,
    variants=[
        ("C++ Programming Result Processor", "Weighted scores, grades and ranking for a programming course", "Programming in C++", (0.2, 0.2, 0.6), 31),
        ("Engineering Mathematics Gradebook", "Result sheet for a first-year maths course", "Engineering Mathematics", (0.1, 0.2, 0.7), 32),
        ("Thermodynamics Gradebook", "Result sheet for a thermodynamics course", "Thermodynamics", (0.15, 0.15, 0.7), 33),
        ("Circuit Theory Gradebook", "Result sheet for an electrical circuits course", "Circuit Theory", (0.2, 0.2, 0.6), 34),
        ("Reservoir Engineering Gradebook", "Result sheet for a petroleum reservoir course", "Reservoir Engineering", (0.1, 0.3, 0.6), 35),
        ("Data Structures Gradebook", "Result sheet for a data structures course", "Data Structures", (0.25, 0.15, 0.6), 36),
        ("Fluid Mechanics Gradebook", "Result sheet for a fluid mechanics course", "Fluid Mechanics", (0.2, 0.1, 0.7), 37),
        ("Digital Logic Gradebook", "Result sheet for a digital logic course", "Digital Logic Design", (0.3, 0.1, 0.6), 38),
        ("Technical Writing Gradebook", "Result sheet for a writing-intensive course", "Technical Writing", (0.3, 0.3, 0.4), 39),
        ("Petroleum Economics Gradebook", "Result sheet for an economics course", "Petroleum Economics", (0.2, 0.2, 0.6), 40),
    ],
)

# ========================================================================================
# 4. PAYROLL  (inheritance + polymorphism)
# ========================================================================================
TPL_PAYROLL = r'''
#include <iostream>
#include <vector>
#include <memory>
#include <string>
#include <iomanip>
using namespace std;

const double OVERTIME = @OT@;
const double COMMISSION = @COMM@;

class Employee {
protected:
    string name;
public:
    explicit Employee(string n) : name(move(n)) {}
    virtual ~Employee() = default;
    virtual double grossPay() const = 0;
    virtual string kind() const = 0;

    double tax() const {
        const double band = 150000.0;
        double g = grossPay();
        return g <= band ? g * 0.05 : band * 0.05 + (g - band) * 0.12;
    }
    const string& getName() const { return name; }
};

class Salaried : public Employee {
    double monthly;
public:
    Salaried(string n, double m) : Employee(move(n)), monthly(m) {}
    double grossPay() const override { return monthly; }
    string kind() const override { return "Salaried"; }
};

class Hourly : public Employee {
    double hours, rate;
public:
    Hourly(string n, double h, double r) : Employee(move(n)), hours(h), rate(r) {}
    double grossPay() const override {
        double regular = hours < 160 ? hours : 160;
        double extra = hours > 160 ? hours - 160 : 0;
        return regular * rate + extra * rate * OVERTIME;
    }
    string kind() const override { return "Hourly"; }
};

class Commission : public Employee {
    double base, sales;
public:
    Commission(string n, double b, double s) : Employee(move(n)), base(b), sales(s) {}
    double grossPay() const override { return base + sales * COMMISSION; }
    string kind() const override { return "Commission"; }
};

int main() {
    cout << "=== @TITLE@ ===\n";
    vector<unique_ptr<Employee>> staff;
    @STAFF@

    cout << left << setw(12) << "Type" << setw(10) << "Name"
         << setw(14) << "Gross" << setw(12) << "Tax" << "Net\n";
    cout << string(58, '-') << "\n";
    double totalGross = 0, totalTax = 0;
    for (const auto& e : staff) {
        double g = e->grossPay(), t = e->tax();
        totalGross += g;
        totalTax += t;
        cout << left << setw(12) << e->kind() << setw(10) << e->getName()
             << fixed << setprecision(2) << setw(14) << g << setw(12) << t << g - t << "\n";
    }
    cout << string(58, '-') << "\n";
    cout << "Total gross payroll : " << totalGross << "\n";
    cout << "Total tax withheld  : " << totalTax << "\n";
    cout << "Total net payable   : " << totalGross - totalTax << "\n";
    return 0;
}
'''


def prep_payroll(v):
    t, d, seed, lo, hi, rate, ot, comm = v
    r = rnd(seed)
    pool = NAMES[:]
    r.shuffle(pool)
    lines = []
    for i in range(2):
        lines.append(f'staff.push_back(make_unique<Salaried>({q(pool[i])}, {round(r.randint(lo, hi), -3)}));')
    for i in range(2, 4):
        lines.append(f'staff.push_back(make_unique<Hourly>({q(pool[i])}, {r.randint(120, 200)}, {rate}));')
    for i in range(4, 6):
        lines.append(f'staff.push_back(make_unique<Commission>({q(pool[i])}, {round(lo * 0.3, -3)}, {round(r.randint(500000, 3000000), -4)}));')
    return dict(TITLE=t, OT=ot, COMM=comm, STAFF="\n    ".join(lines))


arch(
    key="payroll", category="OOP: Inheritance & Polymorphism", level="Intermediate",
    concepts=["abstract base class", "virtual functions & override", "unique_ptr / make_unique", "polymorphic containers", "virtual destructor"],
    ds="vector<unique_ptr<Employee>> holding different employee types",
    time="O(n)", space="O(n)",
    problem="Create the payroll engine for **{title}**. {desc}. Salaried, hourly (with overtime) and commission staff are paid differently, "
            "but the payroll loop must treat them all through one `Employee` interface and compute gross pay, tax and net pay.",
    objectives=["Design an abstract Employee class", "Override pay rules in derived classes", "Process all staff polymorphically",
                "Apply a two-band tax rule and report totals"],
    steps=["Declare `grossPay()` and `kind()` as pure virtual.", "Implement Salaried, Hourly (regular + overtime) and Commission.",
           "Store them as `unique_ptr<Employee>` so each object keeps its true type.", "Loop once to print gross, tax, net; accumulate totals."],
    tests=["Hourly employee with exactly 160 hours", "Hourly employee with overtime", "Gross exactly on the tax band", "Zero sales for a commission employee"],
    pitfalls=["Missing virtual destructor", "Object slicing when storing by value", "Hard-coding pay rules in the loop with if/else on type"],
    ext=["Add a Manager class with bonuses", "Sort payroll by net pay", "Export payslips to files", "Use a factory function"],
    real="HR and accounting systems model different contract types behind one interface exactly like this.",
    template=TPL_PAYROLL, prep=prep_payroll,
    variants=[
        ("Oil Services Payroll", "Monthly payroll for an oilfield services company", 41, 250000, 600000, 2500, 1.5, 0.02),
        ("Hospital Staff Payroll", "Payroll with shift overtime for a hospital", 42, 180000, 450000, 1800, 2.0, 0.01),
        ("School Staff Payroll", "Teaching and support staff payroll", 43, 120000, 320000, 1200, 1.5, 0.01),
        ("Retail Chain Payroll", "Store staff with sales commissions", 44, 100000, 280000, 1000, 1.5, 0.03),
        ("Construction Site Payroll", "Site workers with heavy overtime", 45, 150000, 380000, 1500, 2.0, 0.01),
        ("Bank Branch Payroll", "Branch staff with sales-target commission", 46, 220000, 520000, 2200, 1.5, 0.02),
        ("Logistics Fleet Payroll", "Drivers and dispatchers payroll", 47, 130000, 330000, 1300, 1.75, 0.015),
        ("Software Startup Payroll", "Developers, contractors and sales", 48, 300000, 750000, 3000, 1.5, 0.025),
        ("Hotel Staff Payroll", "Front desk, housekeeping and events", 49, 110000, 260000, 1100, 1.5, 0.02),
        ("Telecom Dealers Payroll", "Dealer network with commission income", 50, 140000, 300000, 1400, 1.5, 0.04),
    ],
)

# ========================================================================================
# 5. QUEUE SIMULATION  (std::queue)
# ========================================================================================
TPL_QUEUE = r'''
#include <iostream>
#include <queue>
#include <vector>
#include <iomanip>
using namespace std;

struct Customer {
    int id;
    int arrival;
    int service;
    int start = 0;
    int wait = 0;
};

int main() {
    cout << "=== @TITLE@ ===\n";
    cout << "Single @SERVER@, first-come first-served (times in minutes)\n\n";

    vector<Customer> all = {
        @DATA@
    };

    queue<Customer> line;
    for (const auto& c : all) line.push(c);

    vector<Customer> served;
    int clock = 0, busy = 0, maxWait = 0;
    double totalWait = 0;

    while (!line.empty()) {
        Customer c = line.front();
        line.pop();
        if (clock < c.arrival) clock = c.arrival;   // server idle until arrival
        c.start = clock;
        c.wait = c.start - c.arrival;
        clock += c.service;
        busy += c.service;
        totalWait += c.wait;
        if (c.wait > maxWait) maxWait = c.wait;
        served.push_back(c);
    }

    cout << left << setw(6) << "ID" << setw(10) << "Arrive" << setw(10) << "Start"
         << setw(10) << "Service" << setw(8) << "Wait" << "Leave\n";
    cout << string(52, '-') << "\n";
    for (const auto& c : served)
        cout << left << setw(6) << c.id << setw(10) << c.arrival << setw(10) << c.start
             << setw(10) << c.service << setw(8) << c.wait << c.start + c.service << "\n";

    cout << fixed << setprecision(2);
    cout << "\nCustomers served    : " << served.size() << "\n";
    cout << "Average waiting time: " << totalWait / served.size() << " min\n";
    cout << "Longest wait        : " << maxWait << " min\n";
    cout << "Server utilisation  : " << 100.0 * busy / clock << "%\n";
    return 0;
}
'''


def prep_queue(v):
    t, d, server, n, gap, svc, seed = v
    r = rnd(seed)
    clock, rows = 0, []
    for i in range(1, n + 1):
        clock += r.randint(0, gap)
        rows.append(f"{{{i}, {clock}, {r.randint(2, svc)}}}")
    return dict(TITLE=t, SERVER=server, DATA=",\n        ".join(rows))


arch(
    key="queue", category="STL Containers", level="Intermediate",
    concepts=["std::queue (FIFO)", "discrete-event simulation", "struct defaults", "performance metrics", "setw/fixed formatting"],
    ds="queue<Customer> + vector<Customer> for the served list",
    time="O(n)", space="O(n)",
    problem="Simulate the **{title}**. {desc}. Customers arrive at known times and need a known service time. "
            "Using a FIFO queue, compute each customer's start time, waiting time and the system's average wait, longest wait and utilisation.",
    objectives=["Use std::queue to model first-come first-served service", "Advance a simulation clock", "Compute waiting statistics",
                "Report server utilisation"],
    steps=["Push all arriving customers into a `queue`.", "While the queue is not empty pop the front customer.",
           "If the clock is earlier than the arrival, jump the clock to the arrival time.", "start = clock; wait = start - arrival; clock += service.",
           "Accumulate total wait, maximum wait and busy time; print the table and statistics."],
    tests=["Everyone arrives at time 0 (long waits)", "Very sparse arrivals (zero waits, low utilisation)", "Single customer", "Identical service times"],
    pitfalls=["Forgetting idle time when the server waits for the next arrival", "Integer division when averaging", "Popping from an empty queue"],
    ext=["Add several servers", "Use random arrivals with std::mt19937", "Add priority customers", "Compare FIFO with shortest-job-first"],
    real="Banks, clinics, toll plazas, call centres and service desks size their staffing with this type of simulation.",
    template=TPL_QUEUE, prep=prep_queue,
    variants=[
        ("Bank Teller Queue Simulation", "Customers waiting for a bank teller", "teller", 10, 6, 8, 101),
        ("Clinic Triage Desk Queue", "Patients waiting at a clinic triage desk", "nurse", 10, 5, 9, 102),
        ("Toll Gate Queue", "Vehicles passing a toll booth", "toll booth", 10, 4, 5, 103),
        ("Fuel Station Pump Queue", "Cars waiting at a fuel pump", "pump attendant", 10, 5, 7, 104),
        ("IT Help Desk Queue", "Staff tickets handled by one agent", "agent", 10, 7, 10, 105),
        ("Pharmacy Counter Queue", "Customers at a pharmacy counter", "pharmacist", 10, 5, 8, 106),
        ("Registrar Office Queue", "Students at the registrar clerk", "clerk", 10, 6, 9, 107),
        ("Car Wash Queue", "Cars waiting for a wash bay", "bay", 10, 8, 12, 108),
        ("Airport Check-in Queue", "Passengers at a check-in desk", "agent", 10, 4, 9, 109),
        ("Food Court Till Queue", "Diners paying at a till", "cashier", 10, 3, 6, 110),
    ],
)


# ========================================================================================
# 6. BRACKET CHECKER  (std::stack)
# ========================================================================================
TPL_STACK = r'''
#include <iostream>
#include <stack>
#include <string>
#include <vector>
using namespace std;

bool isOpen(char c)  { return c == '(' || c == '[' || c == '{'; }
bool isClose(char c) { return c == ')' || c == ']' || c == '}'; }
bool matches(char o, char c) {
    return (o == '(' && c == ')') || (o == '[' && c == ']') || (o == '{' && c == '}');
}

string check(const string& s) {
    stack<pair<char, size_t>> st;          // bracket + position where it was opened
    for (size_t i = 0; i < s.size(); ++i) {
        char c = s[i];
        if (isOpen(c)) {
            st.push({c, i});
        } else if (isClose(c)) {
            if (st.empty())
                return "ERROR: unexpected '" + string(1, c) + "' at position " + to_string(i);
            if (!matches(st.top().first, c))
                return "ERROR: '" + string(1, c) + "' at position " + to_string(i) +
                       " does not match '" + string(1, st.top().first) +
                       "' opened at " + to_string(st.top().second);
            st.pop();
        }
    }
    if (!st.empty())
        return "ERROR: '" + string(1, st.top().first) + "' opened at position " +
               to_string(st.top().second) + " is never closed";
    return "OK";
}

int main() {
    cout << "=== @TITLE@ ===\n";
    vector<string> tests = { @TESTS@ };
    int ok = 0;
    for (const auto& t : tests) {
        string r = check(t);
        if (r == "OK") ++ok;
        cout << "Input : " << t << "\n";
        cout << "Result: " << r << "\n\n";
    }
    cout << ok << " of " << tests.size() << " inputs are balanced.\n";
    return 0;
}
'''


def prep_stack(v):
    return dict(TITLE=v[0], TESTS=qlist(v[2]))


arch(
    key="stack", category="STL Containers", level="Intermediate",
    concepts=["std::stack (LIFO)", "pair<char,size_t>", "string building", "early return", "matching delimiters"],
    ds="stack of (bracket, position) pairs",
    time="O(n)", space="O(n) worst case",
    problem="Build the **{title}**. {desc}. Scan a text and decide whether every (, [ and { has a correctly nested closing partner. "
            "On failure the checker must say what is wrong and where.",
    objectives=["Use a stack to match nested delimiters", "Report the exact position of the first error",
                "Distinguish unexpected, mismatched and unclosed brackets", "Test with good and bad inputs"],
    steps=["Scan characters left to right.", "Push every opening bracket with its index.", "On a closing bracket: stack empty => unexpected; top does not match => mismatch; otherwise pop.",
           "After the scan a non-empty stack means unclosed brackets.", "Return OK or an informative error message."],
    tests=["Empty string", "Only closing brackets", "Properly nested mixed brackets", "Interleaved brackets like ([)]"],
    pitfalls=["Calling top()/pop() on an empty stack", "Checking only counts instead of order", "Forgetting leftovers after the loop"],
    ext=["Support quotes and comments", "Read the text from a file", "Add expression evaluation (shunting-yard)", "Highlight the error with a caret"],
    real="Compilers, IDEs, spreadsheet editors and JSON/HTML validators all run a delimiter-matching pass first.",
    template=TPL_STACK, prep=prep_stack,
    variants=[
        ("Expression Bracket Validator", "Validate brackets in arithmetic expressions", ["(a+b)*(c-d)", "((a+b)*c", "{[()]}", "[(])", "a+b)"]),
        ("Config File Block Checker", "Check nested blocks in a configuration file", ["{ server { port } }", "{ server { port }", "[ { } ] ]", "{ }{ }", "{ ( ] }"]),
        ("Code Editor Auto-Check", "Detect unbalanced brackets before compiling", ["int main() { return (0); }", "for (i=0; i<n; i++ { x[i]=0; }", "if (a[3] > 2) { }", "}{", "void f() {{ }"]),
        ("Spreadsheet Formula Checker", "Check parentheses in spreadsheet formulas", ["=SUM(A1:A5)", "=IF(A1>2,(B1+C1),0", "=((A1))", "=SUM(A1:A5))", "=MAX(A1,[B1])"]),
        ("JSON-like Record Validator", "Validate nested records in a data file", ["{ id: [1,2,3] }", "{ id: [1,2,3 }", "[ { a: 1 }, { b: 2 } ]", "[ { a: 1 }", "{ }]"]),
        ("Math Homework Checker", "Check bracket use in student answers", ["2*(3+[4-1])", "2*(3+[4-1)]", "((2+3)*5", "{(1+2)*[3-4]}", "3+4)"]),
        ("Chemical Formula Bracket Checker", "Validate grouping in chemical formulas", ["Ca(OH)2", "Al2(SO4)3", "Fe2(SO4", "K4[Fe(CN)6]", "Mg(OH]2"]),
        ("Template Syntax Validator", "Check nesting in a page template language", ["{{ name }}", "{{ (a + b) }", "{% for x in [1,2] %}", "[[ ] ]]", "( { [ ] } )"]),
        ("SQL Query Parenthesis Checker", "Check parentheses in SQL snippets", ["SELECT (a+b) FROM t", "WHERE (x IN (1,2)", "((a)) AND (b)", "(a)) AND ((b)", "COUNT(*)"]),
        ("Pipeline Schematic Checker", "Validate nested valve notation in a process diagram", ["[V1(P2)P3]", "[V1(P2]P3)", "{[(V1)]}", "{[(V1)]", "(V1)]"]),
    ],
)

# ========================================================================================
# 7. LINKED LIST  (pointers, dynamic memory)
# ========================================================================================
TPL_LIST = r'''
#include <iostream>
#include <string>
using namespace std;

class LinkedList {
    struct Node {
        string data;
        Node* next;
    };
    Node* head = nullptr;
    size_t count = 0;
public:
    LinkedList() = default;
    LinkedList(const LinkedList&) = delete;
    LinkedList& operator=(const LinkedList&) = delete;
    ~LinkedList() {
        while (head) {
            Node* t = head;
            head = head->next;
            delete t;
        }
    }

    void pushFront(const string& v) { head = new Node{v, head}; ++count; }

    void pushBack(const string& v) {
        Node* n = new Node{v, nullptr};
        if (!head) head = n;
        else {
            Node* cur = head;
            while (cur->next) cur = cur->next;
            cur->next = n;
        }
        ++count;
    }

    bool remove(const string& v) {
        Node* prev = nullptr;
        Node* cur = head;
        while (cur && cur->data != v) { prev = cur; cur = cur->next; }
        if (!cur) return false;
        if (prev) prev->next = cur->next; else head = cur->next;
        delete cur;
        --count;
        return true;
    }

    void reverse() {
        Node* prev = nullptr;
        Node* cur = head;
        while (cur) {
            Node* nx = cur->next;
            cur->next = prev;
            prev = cur;
            cur = nx;
        }
        head = prev;
    }

    bool contains(const string& v) const {
        for (Node* c = head; c; c = c->next) if (c->data == v) return true;
        return false;
    }

    size_t size() const { return count; }

    void print(const string& label) const {
        cout << label << ": ";
        for (Node* c = head; c; c = c->next) cout << c->data << (c->next ? " -> " : "");
        cout << "   [" << count << " items]\n";
    }
};

int main() {
    cout << "=== @TITLE@ ===\n";
    LinkedList list;
    const char* regular[] = { @ITEMS5@ };
    for (const char* s : regular) list.pushBack(s);
    list.print("Initial list (added at the back)");

    list.pushFront(@URGENT@);
    list.print("After adding an urgent @NOUN@ at the front");

    cout << "Remove " << @REMOVE@ << ": " << (list.remove(@REMOVE@) ? "removed" : "not found") << "\n";
    cout << "Remove \"Unknown\": " << (list.remove("Unknown") ? "removed" : "not found") << "\n";
    list.print("After removals");

    list.reverse();
    list.print("After reversing");
    cout << "Contains " << @URGENT@ << "? " << (list.contains(@URGENT@) ? "yes" : "no") << "\n";
    return 0;
}
'''


def prep_list(v):
    t, d, noun, items, rem = v
    return dict(TITLE=t, NOUN=noun, ITEMS5=qlist(items[:5]), URGENT=q(items[5]), REMOVE=q(rem))


arch(
    key="linkedlist", category="Data Structures", level="Intermediate",
    concepts=["singly linked list", "new/delete & destructors", "pointer manipulation", "deleted copy operations (rule of 3/5)", "list reversal"],
    ds="Hand-written singly linked list with head pointer and counter",
    time="pushFront O(1), pushBack/remove/contains O(n), reverse O(n)", space="O(n)",
    problem="Implement the **{title}** with your own singly linked list. {desc}. Items can be added at the back or front, removed by name, "
            "reversed in place and searched, with all memory released safely.",
    objectives=["Allocate and free nodes manually", "Insert at head and tail", "Delete a node anywhere in the list", "Reverse the list by rewiring pointers"],
    steps=["Node = data + next pointer; list keeps `head` and `count`.", "`pushFront`: new node points to old head.", "`pushBack`: walk to the last node and attach.",
           "`remove`: keep `prev` and `cur`; relink around the match and delete it.", "`reverse`: three-pointer technique (prev, cur, next).", "Destructor walks the chain and deletes every node."],
    tests=["Remove the head", "Remove the last node", "Remove a name that is not present", "Reverse a one-item or empty list"],
    pitfalls=["Memory leaks if the destructor is missing", "Losing the rest of the list while deleting", "Shallow copy leading to double delete (copy deleted here)"],
    ext=["Make it a template", "Add a tail pointer for O(1) pushBack", "Convert to a doubly linked list", "Use std::list and compare"],
    real="Playlists, undo history, waiting lists and job spoolers are all chains of nodes that are inserted and removed constantly.",
    template=TPL_LIST, prep=prep_list,
    variants=[
        ("Music Playlist Manager", "Songs queued in a playlist", "song", ["Soco", "Calm Down", "Essence", "Ye", "Last Last", "Water"], "Ye"),
        ("Hospital Waiting List", "Patients waiting to be seen", "patient", ["Mr Obi", "Mrs Bello", "Ms Eze", "Mr Musa", "Mrs Ade", "Emergency Case"], "Mr Musa"),
        ("To-Do Task List", "Personal tasks added and cancelled", "task", ["Write report", "Email supervisor", "Buy data", "Run simulation", "Pay bills", "Submit form"], "Buy data"),
        ("Train Coach Chain", "Coaches coupled to a locomotive", "coach", ["Coach A", "Coach B", "Coach C", "Coach D", "Coach E", "Engine"], "Coach C"),
        ("Browser History Tracker", "Pages visited in order", "page", ["home", "news", "mail", "docs", "maps", "search"], "mail"),
        ("Print Job Spooler", "Documents waiting for the printer", "job", ["Thesis.pdf", "Invoice.doc", "Slides.ppt", "Form.pdf", "Notes.txt", "Urgent.pdf"], "Form.pdf"),
        ("Delivery Route Stops", "Stops on a courier route", "stop", ["Rumuola", "Mile 1", "Garrison", "Rumuokoro", "Trans-Amadi", "Depot"], "Garrison"),
        ("Shopping Cart Items", "Items in an online cart", "item", ["Rice", "Beans", "Yam", "Palm Oil", "Tomatoes", "Gift Card"], "Beans"),
        ("Event Guest List", "Guests to be seated at an event", "guest", ["Chief Ade", "Dr Okon", "Mrs Peters", "Engr Ali", "Prof Dune", "Special Guest"], "Dr Okon"),
        ("Maintenance Job Chain", "Work orders for a maintenance crew", "work order", ["Inspect pump", "Change filter", "Lubricate bearings", "Test valve", "Calibrate gauge", "Emergency repair"], "Test valve"),
    ],
)

# ========================================================================================
# 8. BINARY SEARCH TREE
# ========================================================================================
TPL_BST = r'''
#include <iostream>
#include <string>
#include <vector>
#include <algorithm>
using namespace std;

struct Node {
    int key;
    string value;
    Node *left = nullptr, *right = nullptr;
    Node(int k, string v) : key(k), value(move(v)) {}
};

class BST {
    Node* root = nullptr;

    Node* insert(Node* n, int k, const string& v) {
        if (!n) return new Node(k, v);
        if (k < n->key) n->left = insert(n->left, k, v);
        else if (k > n->key) n->right = insert(n->right, k, v);
        else n->value = v;                       // duplicate key: update
        return n;
    }
    void inorder(const Node* n) const {
        if (!n) return;
        inorder(n->left);
        cout << "  " << n->key << "  " << n->value << "\n";
        inorder(n->right);
    }
    int height(const Node* n) const { return n ? 1 + max(height(n->left), height(n->right)) : 0; }
    int leaves(const Node* n) const {
        if (!n) return 0;
        if (!n->left && !n->right) return 1;
        return leaves(n->left) + leaves(n->right);
    }
    void destroy(Node* n) {
        if (!n) return;
        destroy(n->left);
        destroy(n->right);
        delete n;
    }
public:
    ~BST() { destroy(root); }
    void insert(int k, const string& v) { root = insert(root, k, v); }
    void printSorted() const { inorder(root); }
    int height() const { return height(root); }
    int leaves() const { return leaves(root); }

    const string* find(int k, int& steps) const {
        const Node* c = root;
        steps = 0;
        while (c) {
            ++steps;
            if (k == c->key) return &c->value;
            c = (k < c->key) ? c->left : c->right;
        }
        return nullptr;
    }
    int minKey() const { const Node* c = root; while (c->left) c = c->left; return c->key; }
    int maxKey() const { const Node* c = root; while (c->right) c = c->right; return c->key; }
};

int main() {
    cout << "=== @TITLE@ ===\n";
    BST tree;
    vector<pair<int, string>> records = {
        @RECORDS@
    };
    for (const auto& r : records) tree.insert(r.first, r.second);

    cout << "Records in sorted key order:\n";
    tree.printSorted();

    int steps = 0;
    int wanted = records[2].first;
    const string* hit = tree.find(wanted, steps);
    cout << "\nSearch " << wanted << ": " << (hit ? *hit : "not found") << " (" << steps << " comparisons)\n";
    const string* miss = tree.find(1, steps);
    cout << "Search 1: " << (miss ? *miss : "not found") << " (" << steps << " comparisons)\n";

    cout << "\nSmallest key: " << tree.minKey() << "\n";
    cout << "Largest key : " << tree.maxKey() << "\n";
    cout << "Tree height : " << tree.height() << "\n";
    cout << "Leaf nodes  : " << tree.leaves() << "\n";
    return 0;
}
'''


def prep_bst(v):
    t, d, names, seed = v
    r = rnd(seed)
    keys = set()
    while len(keys) < len(names):
        keys.add(r.randint(100, 999))
    keys = list(keys)
    r.shuffle(keys)
    recs = [f'{{{k}, {q(n)}}}' for k, n in zip(keys, names)]
    return dict(TITLE=t, RECORDS=",\n        ".join(recs))


arch(
    key="bst", category="Data Structures", level="Advanced",
    concepts=["binary search tree", "recursion", "in-order traversal", "tree height & leaves", "dynamic memory cleanup"],
    ds="Pointer-based binary search tree keyed by integer",
    time="insert/search O(h) (O(log n) balanced, O(n) worst)", space="O(n)",
    problem="Create the **{title}**. {desc}. Records are inserted into a binary search tree so they can be searched quickly by numeric key, "
            "listed in sorted order, and analysed (height, number of leaves, smallest and largest key).",
    objectives=["Insert recursively keeping the BST property", "List records with an in-order traversal", "Search iteratively and count comparisons",
                "Measure tree shape and free all nodes"],
    steps=["Each node stores key, value and two child pointers.", "Insert: go left for smaller, right for larger, update on equal key.",
           "In-order traversal (left, node, right) prints sorted keys.", "Search walks down comparing keys and counts steps.",
           "Height = 1 + max(left, right); leaves have no children; destructor deletes post-order."],
    tests=["Insert keys in already sorted order (degenerate tree)", "Search the root key", "Search a missing key", "Duplicate key insertion"],
    pitfalls=["Forgetting to return the (possibly new) subtree root in recursion", "Memory leak without a destructor", "Unbalanced tree with sorted input"],
    ext=["Implement delete", "Add AVL balancing", "Add range queries", "Compare with std::map"],
    real="Directory services, indexes and symbol tables use ordered trees to keep lookups fast as data grows.",
    template=TPL_BST, prep=prep_bst,
    variants=[
        ("Phone Directory Search Tree", "Contacts keyed by phone code", ["Ada Obi", "Bola Ade", "Chika Eze", "Dami Ojo", "Emeka Nwosu", "Fola Bello", "Gift Peters"], 201),
        ("Student Records by Matric Number", "Student files keyed by matric number", ["Hauwa Musa", "Ife Alade", "Jide Okon", "Kemi Ali", "Lola Ibe", "Musa Dan", "Ngozi Uche"], 202),
        ("Product Catalogue by SKU", "Products keyed by SKU number", ["Laptop", "Router", "Monitor", "Keyboard", "Mouse", "Printer", "Scanner"], 203),
        ("Library Book Index", "Books keyed by catalogue number", ["Algorithms", "Thermodynamics", "Calculus", "Fluid Flow", "Electronics", "Statistics", "Geology"], 204),
        ("Patient Records by Folder Number", "Patient folders keyed by number", ["Patient A", "Patient B", "Patient C", "Patient D", "Patient E", "Patient F", "Patient G"], 205),
        ("Vehicle Registry by Plate Code", "Vehicles keyed by plate code", ["Toyota Camry", "Honda Accord", "Kia Rio", "Ford Focus", "Nissan Almera", "Mazda 3", "Hyundai Accent"], 206),
        ("Employee Directory by Staff ID", "Staff records keyed by staff ID", ["Engr Ali", "Dr Bello", "Mrs Cole", "Mr Dike", "Ms Ezra", "Mr Femi", "Mrs Gold"], 207),
        ("Well Register by Well ID", "Oil wells keyed by well number", ["Ogbele-1", "Obigbo-2", "Rumuekpe-3", "Nkpoku-4", "Ebocha-5", "Okpai-6", "Umuechem-7"], 208),
        ("Customer Accounts by Account Number", "Accounts keyed by account number", ["Zenith Ltd", "Alpha Foods", "Delta Print", "Metro Gas", "Sun Farms", "Blue Tech", "Rock Mines"], 209),
        ("Course Catalogue by Course Code", "Courses keyed by numeric code", ["Programming", "Reservoir Eng", "Drilling", "Petrophysics", "Production Eng", "Numerical Methods", "Data Science"], 210),
    ],
)

# ========================================================================================
# 9. DIJKSTRA  (graphs)
# ========================================================================================
TPL_DIJKSTRA = r'''
#include <iostream>
#include <vector>
#include <string>
#include <queue>
#include <climits>
#include <functional>
#include <algorithm>
#include <iomanip>
using namespace std;

struct Edge {
    int to;
    int w;
};

int main() {
    cout << "=== @TITLE@ ===\n";
    const vector<string> names = { @NAMES@ };
    const int N = static_cast<int>(names.size());
    vector<vector<Edge>> g(N);

    auto link = [&](int a, int b, int w) {
        g[a].push_back({b, w});
        g[b].push_back({a, w});
    };
    @LINKS@

    vector<int> dist(N, INT_MAX), parent(N, -1);
    priority_queue<pair<int, int>, vector<pair<int, int>>, greater<>> pq;
    dist[0] = 0;
    pq.push({0, 0});

    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d > dist[u]) continue;                 // stale entry
        for (const auto& e : g[u]) {
            if (dist[u] + e.w < dist[e.to]) {
                dist[e.to] = dist[u] + e.w;
                parent[e.to] = u;
                pq.push({dist[e.to], e.to});
            }
        }
    }

    cout << "Shortest routes from " << names[0] << " (distance in @UNIT@)\n\n";
    cout << left << setw(18) << "Destination" << setw(10) << "Distance" << "Route\n";
    cout << string(60, '-') << "\n";
    for (int i = 1; i < N; ++i) {
        cout << left << setw(18) << names[i];
        if (dist[i] == INT_MAX) { cout << "unreachable\n"; continue; }
        cout << setw(10) << dist[i];
        vector<int> path;
        for (int v = i; v != -1; v = parent[v]) path.push_back(v);
        reverse(path.begin(), path.end());
        for (size_t k = 0; k < path.size(); ++k) cout << names[path[k]] << (k + 1 < path.size() ? " > " : "");
        cout << "\n";
    }
    return 0;
}
'''


def prep_dijkstra(v):
    t, d, nodes, unit, lo, hi, seed = v
    r = rnd(seed)
    n = len(nodes)
    edges = {}
    for i in range(n):
        j = (i + 1) % n
        edges[(min(i, j), max(i, j))] = r.randint(lo, hi)
    extra = 0
    while extra < 3:
        a, b = r.randint(0, n - 1), r.randint(0, n - 1)
        key = (min(a, b), max(a, b))
        if a != b and key not in edges:
            edges[key] = r.randint(lo, hi)
            extra += 1
    links = [f"link({a}, {b}, {w});   // {nodes[a]} <-> {nodes[b]}" for (a, b), w in sorted(edges.items())]
    return dict(TITLE=t, NAMES=qlist(nodes), UNIT=unit, LINKS="\n    ".join(links))


arch(
    key="dijkstra", category="Graph Algorithms", level="Advanced",
    concepts=["weighted graph (adjacency list)", "Dijkstra's algorithm", "std::priority_queue + greater<>", "structured bindings (C++17)", "path reconstruction"],
    ds="Adjacency list vector<vector<Edge>>, min-heap of (distance, node)",
    time="O((V + E) log V)", space="O(V + E)",
    problem="Write the route planner for the **{title}**. {desc}. The network is an undirected weighted graph; "
            "find the shortest distance from the first location to every other one and print the actual route taken.",
    objectives=["Represent the network as an adjacency list", "Implement Dijkstra with a priority queue", "Rebuild routes with a parent array", "Handle unreachable nodes"],
    steps=["Initialise all distances to infinity and the source to 0.", "Push (0, source) in a min-heap.", "Pop the closest node; skip it if the entry is stale.",
           "Relax each neighbour: if dist[u] + w < dist[v] update dist, parent and push.", "Walk the parent chain backwards from each destination and reverse it to print the route."],
    tests=["Destination directly connected by the cheapest edge", "Destination where a detour is shorter than the direct link", "Add an isolated node (unreachable)", "All weights equal"],
    pitfalls=["Using Dijkstra with negative weights", "Overflow when adding to INT_MAX", "Not skipping stale heap entries"],
    ext=["Choose any source from the keyboard", "Add one-way roads", "Compare with Bellman-Ford", "Add A* with coordinates"],
    real="Navigation apps, logistics routing, network packet routing and pipeline planning rely on this algorithm.",
    template=TPL_DIJKSTRA, prep=prep_dijkstra,
    variants=[
        ("City Road Route Planner", "Distances between South-South and South-East cities", ["Port Harcourt", "Aba", "Owerri", "Enugu", "Uyo", "Calabar"], "km", 40, 200, 301),
        ("Campus Shortest Walking Route", "Walking paths between campus facilities", ["Main Gate", "Library", "Hostel", "Lecture Hall", "Cafeteria", "Sports Complex"], "metres", 80, 600, 302),
        ("Pipeline Network Planner", "Cheapest flow path through oil and gas facilities", ["Wellhead", "Manifold", "Pump Station", "Terminal", "Refinery", "Depot"], "km", 5, 60, 303),
        ("Courier Dispatch Network", "Delivery times between hubs and zones", ["Hub", "Zone-A", "Zone-B", "Zone-C", "Zone-D", "Zone-E"], "minutes", 8, 45, 304),
        ("Electric Grid Route Planner", "Line lengths between substations", ["Station-1", "Station-2", "Station-3", "Station-4", "Station-5", "Station-6"], "km", 10, 90, 305),
        ("Airline Route Planner", "Flight times between airports", ["Lagos", "Abuja", "Port Harcourt", "Kano", "Enugu", "Calabar"], "minutes", 45, 150, 306),
        ("Ambulance Routing Planner", "Travel times between hospital and districts", ["Hospital", "Clinic-A", "Clinic-B", "Market", "School", "Stadium"], "minutes", 3, 20, 307),
        ("Delivery Drone Corridor Planner", "Flight corridors between towers", ["Base", "Tower-1", "Tower-2", "Tower-3", "Tower-4", "Tower-5"], "metres", 200, 1500, 308),
        ("Fibre Optic Cable Planner", "Cable run lengths between nodes", ["POP", "Node-A", "Node-B", "Node-C", "Node-D", "Node-E"], "km", 2, 35, 309),
        ("Rail Network Planner", "Track distances between major cities", ["Lagos", "Ibadan", "Abuja", "Kaduna", "Kano", "Port Harcourt"], "km", 100, 600, 310),
    ],
)

# ========================================================================================
# 10. SORTING & SEARCHING BENCHMARK
# ========================================================================================
TPL_SORT = r'''
#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <iomanip>
using namespace std;

struct Rec {
    string label;
    int value;
};

long long bubbleSort(vector<Rec> v, vector<Rec>& out) {
    long long cmp = 0;
    for (size_t i = 0; i + 1 < v.size(); ++i) {
        bool swapped = false;
        for (size_t j = 0; j + 1 < v.size() - i; ++j) {
            ++cmp;
            if (v[j].value > v[j + 1].value) { swap(v[j], v[j + 1]); swapped = true; }
        }
        if (!swapped) break;
    }
    out = v;
    return cmp;
}

long long selectionSort(vector<Rec> v, vector<Rec>& out) {
    long long cmp = 0;
    for (size_t i = 0; i + 1 < v.size(); ++i) {
        size_t m = i;
        for (size_t j = i + 1; j < v.size(); ++j) {
            ++cmp;
            if (v[j].value < v[m].value) m = j;
        }
        swap(v[i], v[m]);
    }
    out = v;
    return cmp;
}

int binarySearch(const vector<Rec>& v, int target, int& probes) {
    int lo = 0, hi = static_cast<int>(v.size()) - 1;
    probes = 0;
    while (lo <= hi) {
        int mid = (lo + hi) / 2;
        ++probes;
        if (v[mid].value == target) return mid;
        if (v[mid].value < target) lo = mid + 1; else hi = mid - 1;
    }
    return -1;
}

int main() {
    cout << "=== @TITLE@ ===\n";
    vector<Rec> data = {
        @ROWS@
    };

    vector<Rec> a, b, c = data;
    long long cmpBubble = bubbleSort(data, a);
    long long cmpSelect = selectionSort(data, b);
    long long cmpStd = 0;
    sort(c.begin(), c.end(), [&](const Rec& x, const Rec& y) { ++cmpStd; return x.value < y.value; });

    bool agree = true;
    for (size_t i = 0; i < data.size(); ++i)
        if (a[i].value != b[i].value || b[i].value != c[i].value) agree = false;

    cout << "Sorted by value (ascending, unit: @UNIT@):\n";
    for (size_t i = 0; i < c.size(); ++i)
        cout << "  " << setw(2) << i + 1 << ". " << left << setw(12) << c[i].label << right << c[i].value << "\n";

    cout << "\nComparisons used for " << data.size() << " records\n";
    cout << "  Bubble sort    : " << cmpBubble << "\n";
    cout << "  Selection sort : " << cmpSelect << "\n";
    cout << "  std::sort      : " << cmpStd << "\n";
    cout << "All three algorithms agree: " << (agree ? "yes" : "NO") << "\n";

    int probes = 0;
    int target = data[7].value;
    int pos = binarySearch(c, target, probes);
    cout << "\nBinary search for " << target << ": " << (pos >= 0 ? c[pos].label : "not found")
         << " (" << probes << " probes)\n";
    pos = binarySearch(c, @MISSING@, probes);
    cout << "Binary search for @MISSING@: " << (pos >= 0 ? c[pos].label : "not found")
         << " (" << probes << " probes)\n";
    return 0;
}
'''


def prep_sort(v):
    t, d, label, unit, lo, hi, seed = v
    r = rnd(seed)
    rows = [f'{{"{label}-{i:02d}", {r.randint(lo, hi)}}}' for i in range(1, 15)]
    return dict(TITLE=t, UNIT=unit, MISSING=hi + 1, ROWS=",\n        ".join(rows))


arch(
    key="sorting", category="Arrays & Algorithms", level="Beginner",
    concepts=["bubble sort", "selection sort", "std::sort with lambda", "binary search", "operation counting"],
    ds="vector<Rec> (label, value) sorted three ways",
    time="Bubble/Selection O(n^2), std::sort O(n log n), binary search O(log n)", space="O(n) copies",
    problem="Create a data-ranking tool: **{title}**. {desc}. Sort 14 records with bubble sort, selection sort and std::sort, "
            "count comparisons to see the efficiency gap, then locate values with binary search.",
    objectives=["Implement two classic O(n^2) sorts", "Use std::sort with a custom comparator", "Count comparisons for each algorithm",
                "Search a sorted list in O(log n)"],
    steps=["Keep the original data intact; each sort works on a copy.", "Bubble sort: repeated adjacent swaps with an early-exit flag.", "Selection sort: pick the minimum of the unsorted part each pass.",
           "std::sort with a lambda that also increments a counter.", "Compare the outputs, then run binary search for an existing and a missing value."],
    tests=["Already sorted data", "Reverse sorted data", "All values equal", "Search for the first and last element"],
    pitfalls=["Sorting the original and losing the input order", "Binary search on unsorted data", "Off-by-one in loop bounds"],
    ext=["Add insertion sort and merge sort", "Time each algorithm with <chrono>", "Sort by label as a tie-breaker", "Generate 10,000 random records"],
    real="Ranking wells, products, staff or flights is everyday work; knowing algorithm cost matters when data grows.",
    template=TPL_SORT, prep=prep_sort,
    variants=[
        ("Oil Well Output Ranking", "Rank wells by daily production", "Well", "bbl/day", 200, 5000, 401),
        ("Student Score Sorting", "Rank students by exam mark", "Student", "marks", 20, 100, 402),
        ("Delivery Truck Mileage Sort", "Rank trucks by distance covered", "Truck", "km", 1000, 90000, 403),
        ("Sensor Reading Ranking", "Rank pressure sensors by reading", "Sensor", "kPa", 90, 400, 404),
        ("Salary Band Sorting", "Order staff by monthly salary", "Staff", "NGN", 80000, 900000, 405),
        ("Product Sales Ranking", "Rank products by units sold", "Product", "units", 10, 900, 406),
        ("Lab Sample Concentration Sort", "Order lab samples by concentration", "Sample", "ppm", 5, 500, 407),
        ("Flight Delay Ranking", "Rank flights by delay", "Flight", "min", 0, 240, 408),
        ("House Rent Comparison", "Order apartments by annual rent", "Apartment", "NGN", 300000, 3500000, 409),
        ("Server Response Time Sort", "Rank servers by response time", "Server", "ms", 5, 800, 410),
    ],
)

# ========================================================================================
# 11. FILE HANDLING (CSV)
# ========================================================================================
TPL_FILE = r'''
#include <iostream>
#include <fstream>
#include <sstream>
#include <map>
#include <vector>
#include <string>
#include <iomanip>
#include <cstdio>
using namespace std;

struct Row {
    string cat;
    double amt;
};

int main() {
    cout << "=== @TITLE@ ===\n";
    const string path = "@FNAME@_data.csv";
    vector<Row> rows = {
        @ROWS@
    };

    {   // ---- write the file ----
        ofstream out(path);
        if (!out) { cerr << "Cannot create " << path << "\n"; return 1; }
        out << "category,amount\n" << fixed << setprecision(2);
        for (const auto& r : rows) out << r.cat << "," << r.amt << "\n";
        out << "corrupted line without comma\n";        // deliberate bad data
        out << @BADCAT@ << ",abc\n";                      // deliberate bad number
    }
    cout << "Wrote " << rows.size() + 2 << " data lines to " << path << "\n\n";

    // ---- read it back and summarise ----
    ifstream in(path);
    if (!in) { cerr << "Cannot open " << path << "\n"; return 1; }
    string line;
    getline(in, line);                                  // skip header
    map<string, double> total;
    map<string, int> count;
    int bad = 0;
    while (getline(in, line)) {
        stringstream ss(line);
        string cat, amtText;
        if (!getline(ss, cat, ',') || !getline(ss, amtText)) { ++bad; continue; }
        try {
            double a = stod(amtText);
            total[cat] += a;
            ++count[cat];
        } catch (const exception&) {
            ++bad;
        }
    }
    in.close();

    cout << left << setw(16) << "Category" << setw(8) << "Count" << setw(14) << "Total" << "Average\n";
    cout << string(48, '-') << "\n";
    double grand = 0;
    cout << fixed << setprecision(2);
    for (const auto& [cat, sum] : total) {
        cout << left << setw(16) << cat << setw(8) << count[cat] << setw(14) << sum << sum / count[cat] << "\n";
        grand += sum;
    }
    cout << string(48, '-') << "\n";
    cout << "Grand total: " << grand << "\n";
    cout << "Invalid lines skipped: " << bad << "\n";

    remove(path.c_str());                               // tidy up
    return 0;
}
'''


def prep_file(v):
    t, d, fname, cats, lo, hi, seed = v
    r = rnd(seed)
    rows = [f'{{{q(r.choice(cats))}, {round(r.uniform(lo, hi), 2)}}}' for _ in range(12)]
    return dict(TITLE=t, FNAME=fname, BADCAT=q(cats[0]), ROWS=",\n        ".join(rows))


arch(
    key="file", category="File I/O", level="Intermediate",
    concepts=["ofstream / ifstream", "CSV parsing with stringstream", "std::map aggregation", "try/catch around stod", "structured bindings"],
    ds="map<string,double> totals and map<string,int> counts",
    time="O(n log k) for n lines and k categories", space="O(k)",
    problem="Write a data-logging utility: **{title}**. {desc}. Save records to a CSV file, read the file back, "
            "tolerate corrupted lines, and summarise totals and averages per category.",
    objectives=["Write and read a text file safely", "Split CSV lines with stringstream/getline", "Aggregate with std::map", "Skip invalid lines without crashing"],
    steps=["Open `ofstream`, write a header and each record with fixed 2-decimal formatting.", "Append two deliberately bad lines to demonstrate validation.",
           "Open `ifstream`, skip the header, `getline` each line.", "Split on the comma; convert the amount with `stod` inside try/catch.",
           "Accumulate per-category totals/counts, print a table, delete the temp file."],
    tests=["Empty file", "File with only a header", "Amount with extra spaces", "Missing file (open fails)"],
    pitfalls=["Not checking that the stream opened", "Forgetting precision when writing doubles", "Commas inside fields breaking naive splitting"],
    ext=["Accept the filename from the user", "Append to an existing file", "Sort categories by total", "Export the summary to another file"],
    real="Sales ledgers, farm records, billing logs and sensor exports are all handled as delimited text files.",
    template=TPL_FILE, prep=prep_file,
    variants=[
        ("Daily Sales Ledger", "Summarise a shop's daily sales by department", "sales", ["Food", "Drinks", "Toiletries", "Stationery"], 500, 15000, 501),
        ("Fuel Consumption Log", "Totals of fuel use by equipment type", "fuel", ["Generator", "Truck", "Car", "Boat"], 20, 400, 502),
        ("Student Fee Payments", "Fee income by fee type", "fees", ["Tuition", "Hostel", "Library", "Medical"], 5000, 150000, 503),
        ("Farm Harvest Record", "Harvest weight by crop", "harvest", ["Cassava", "Yam", "Maize", "Plantain"], 50, 900, 504),
        ("Hospital Billing Records", "Billing totals by service", "billing", ["Consultation", "Drugs", "Lab", "Ward"], 1000, 60000, 505),
        ("Utility Bills Tracker", "Monthly bills by utility", "utility", ["Electricity", "Water", "Internet", "Waste"], 2000, 45000, 506),
        ("Transport Fare Records", "Fare collections by mode", "fares", ["Bus", "Taxi", "Keke", "Ferry"], 100, 3000, 507),
        ("Project Expense Report", "Project spending by cost type", "expenses", ["Labour", "Materials", "Transport", "Permits"], 10000, 400000, 508),
        ("Church Offering Register", "Contributions by category", "offering", ["Tithe", "Offering", "Building", "Welfare"], 1000, 80000, 509),
        ("Production Downtime Log", "Downtime hours by equipment", "downtime", ["Pump", "Compressor", "Boiler", "Generator"], 1, 30, 510),
    ],
)

# ========================================================================================
# 12. TEXT ANALYTICS
# ========================================================================================
TPL_TEXT = r'''
#include <iostream>
#include <map>
#include <vector>
#include <string>
#include <algorithm>
#include <cctype>
#include <iomanip>
using namespace std;

int main() {
    cout << "=== @TITLE@ ===\n";
    const string text = R"(@TEXT@)";
    cout << "Text: " << text << "\n\n";

    map<string, int> freq;
    string word, longest;
    int words = 0, sentences = 0, vowels = 0, letters = 0;

    auto endWord = [&]() {
        if (word.empty()) return;
        ++freq[word];
        ++words;
        if (word.size() > longest.size()) longest = word;
        word.clear();
    };

    for (char raw : text) {
        char ch = static_cast<char>(tolower(static_cast<unsigned char>(raw)));
        if (raw == '.' || raw == '!' || raw == '?') ++sentences;
        if (isalpha(static_cast<unsigned char>(ch))) {
            word += ch;
            ++letters;
            if (ch == 'a' || ch == 'e' || ch == 'i' || ch == 'o' || ch == 'u') ++vowels;
        } else {
            endWord();
        }
    }
    endWord();

    vector<pair<string, int>> ranked(freq.begin(), freq.end());
    sort(ranked.begin(), ranked.end(), [](const auto& a, const auto& b) {
        if (a.second != b.second) return a.second > b.second;
        return a.first < b.first;
    });

    cout << "Words           : " << words << "\n";
    cout << "Distinct words  : " << freq.size() << "\n";
    cout << "Sentences       : " << sentences << "\n";
    cout << "Letters         : " << letters << " (" << vowels << " vowels)\n";
    cout << "Longest word    : " << longest << "\n";
    cout << fixed << setprecision(2);
    cout << "Avg word length : " << static_cast<double>(letters) / words << "\n\n";

    cout << "Top words:\n";
    for (size_t i = 0; i < ranked.size() && i < 6; ++i)
        cout << "  " << left << setw(12) << ranked[i].first << ranked[i].second << "\n";
    return 0;
}
'''


def prep_text(v):
    return dict(TITLE=v[0], TEXT=v[2])


arch(
    key="text", category="String Processing", level="Beginner",
    concepts=["std::string", "raw string literals", "<cctype> (isalpha, tolower)", "std::map word counts", "lambda capture by reference"],
    ds="map<string,int> frequency table, sorted copy in a vector of pairs",
    time="O(n + k log k)", space="O(k)",
    problem="Develop a text analyser: **{title}**. {desc}. Count words, sentences, vowels and letters, find the longest word "
            "and list the most frequent words (case-insensitive).",
    objectives=["Tokenise text manually", "Normalise case and ignore punctuation", "Count frequencies with std::map", "Rank by frequency with a tie-break"],
    steps=["Walk the text character by character.", "Letters extend the current word; any other character ends it.", "Each finished word updates the map, word count and longest word.",
           "Copy the map to a vector and sort by count descending then alphabetically.", "Print the statistics and the top six words."],
    tests=["Text without final punctuation", "Repeated punctuation like '...'", "Only one word", "Mixed upper and lower case"],
    pitfalls=["Passing a negative char to isalpha", "Forgetting the last word at end of text", "Counting punctuation as part of words"],
    ext=["Remove stop words", "Read the text from a file", "Detect palindromes", "Show a bar chart with asterisks"],
    real="Feedback mining, log monitoring, spam filtering and report review all begin with simple word statistics.",
    template=TPL_TEXT, prep=prep_text,
    variants=[
        ("Customer Feedback Analyzer", "Find common themes in customer comments",
         "The delivery was fast and the packaging was good. The phone works well but the charger is weak. Support was slow, but the agent was polite. I will order again because the price was good."),
        ("Server Log Keyword Counter", "Count warning and error keywords in a log",
         "ERROR disk full on node one. WARNING memory high on node two. ERROR timeout on node one. INFO backup finished on node three. ERROR disk full on node two."),
        ("News Headline Word Counter", "Spot trending words in headlines",
         "Oil prices rise as demand grows. Government plans new refinery project. Refinery workers demand better pay. Prices fall as supply grows."),
        ("SMS Spam Keyword Detector", "Find spam-like words in text messages",
         "Win free money now. Claim your free prize today. Meeting moved to noon. Free entry to win a new phone. Send the report before noon."),
        ("Lecture Notes Summariser", "Find key terms in lecture notes",
         "A queue is a first in first out structure. A stack is a last in first out structure. Both structures support push and pop style operations. A queue serves the oldest item first."),
        ("Social Media Post Analyzer", "Count words in campus social posts",
         "Loving the new campus library! Great study spaces, great coffee. The library is open late and the study rooms are quiet. Great place to study!"),
        ("Recipe Ingredient Frequency", "Count ingredients and actions in a recipe",
         "Fry the onions in oil. Add tomatoes and pepper to the onions. Stir the sauce and add salt. Cook the rice in the sauce until the rice is soft."),
        ("Weather Report Analyzer", "Summarise words in a forecast",
         "Rain is expected today with strong winds. Rain will ease by evening but winds stay strong. Tomorrow will be dry and sunny with light winds."),
        ("Safety Incident Report Analyzer", "Find hazards repeated in an incident report",
         "A worker slipped near the pump. The pump area was wet. Safety officers marked the wet area. Another worker reported a loose cable near the pump. The cable was fixed."),
        ("Exam Question Keyword Counter", "Find which topics an exam paper stresses",
         "Explain the queue structure and state two uses of a queue. Define a stack and explain how a stack differs from a queue. List two uses of a stack."),
    ],
)


# ========================================================================================
# 13. LINEAR SYSTEM SOLVER (Gaussian elimination)
# ========================================================================================
TPL_GAUSS = r'''
#include <iostream>
#include <vector>
#include <string>
#include <cmath>
#include <iomanip>
using namespace std;

using Matrix = vector<vector<double>>;

bool solve(Matrix a, vector<double> b, vector<double>& x) {
    int n = static_cast<int>(a.size());
    for (int c = 0; c < n; ++c) {
        int p = c;                                           // partial pivoting
        for (int r = c + 1; r < n; ++r)
            if (fabs(a[r][c]) > fabs(a[p][c])) p = r;
        if (fabs(a[p][c]) < 1e-12) return false;             // singular matrix
        swap(a[p], a[c]);
        swap(b[p], b[c]);
        for (int r = c + 1; r < n; ++r) {
            double f = a[r][c] / a[c][c];
            for (int k = c; k < n; ++k) a[r][k] -= f * a[c][k];
            b[r] -= f * b[c];
        }
    }
    x.assign(n, 0.0);
    for (int i = n - 1; i >= 0; --i) {                       // back substitution
        double s = b[i];
        for (int j = i + 1; j < n; ++j) s -= a[i][j] * x[j];
        x[i] = s / a[i][i];
    }
    return true;
}

int main() {
    cout << "=== @TITLE@ ===\n";
    const vector<string> names = { @NAMES@ };
    Matrix A = {
        @MATRIX@
    };
    vector<double> b = { @B@ };
    const int n = static_cast<int>(A.size());

    cout << "System of equations (A x = b):\n";
    cout << fixed << setprecision(1);
    for (int i = 0; i < n; ++i) {
        cout << "  ";
        for (int j = 0; j < n; ++j) cout << setw(6) << A[i][j] << " " << left << setw(8) << names[j] << right;
        cout << "= " << b[i] << "\n";
    }

    vector<double> x;
    if (!solve(A, b, x)) {
        cout << "The system is singular - no unique solution.\n";
        return 1;
    }

    cout << fixed << setprecision(4) << "\nSolution:\n";
    for (int i = 0; i < n; ++i) cout << "  " << left << setw(10) << names[i] << "= " << right << x[i] << "\n";

    double maxResidual = 0;
    for (int i = 0; i < n; ++i) {
        double s = 0;
        for (int j = 0; j < n; ++j) s += A[i][j] * x[j];
        maxResidual = max(maxResidual, fabs(s - b[i]));
    }
    cout << scientific << setprecision(2) << "\nLargest residual |Ax - b| = " << maxResidual << "\n";
    return 0;
}
'''


def prep_gauss(v):
    t, d, vars_, seed = v
    r = rnd(seed)
    n = len(vars_)
    rows = []
    for i in range(n):
        row = [r.randint(-4, 4) for _ in range(n)]
        row[i] = r.randint(14, 20)
        rows.append("{" + ", ".join(f"{c}.0" for c in row) + "}")
    b = ", ".join(f"{r.randint(10, 90)}.0" for _ in range(n))
    return dict(TITLE=t, NAMES=qlist(vars_), MATRIX=",\n        ".join(rows), B=b)


arch(
    key="gauss", category="Numerical Methods", level="Advanced",
    concepts=["2-D vectors as matrices", "Gaussian elimination", "partial pivoting", "back substitution", "residual check"],
    ds="vector<vector<double>> matrix and right-hand-side vector",
    time="O(n^3)", space="O(n^2)",
    problem="Write an engineering solver: **{title}**. {desc}. The unknowns satisfy a linear system A x = b. "
            "Solve it with Gaussian elimination using partial pivoting and verify the answer with a residual check.",
    objectives=["Store and print a matrix", "Eliminate below the pivot with row swaps", "Back-substitute to find the unknowns", "Detect singular systems and check the error"],
    steps=["Copy A and b (they are passed by value so the originals survive).", "For each column pick the largest absolute pivot and swap rows.",
           "Subtract multiples of the pivot row to zero the entries below.", "Back-substitute from the last row upwards.", "Compute max |Ax - b| to confirm accuracy."],
    tests=["Identity matrix (answer = b)", "A matrix with two equal rows (singular)", "A system needing a row swap (zero on the diagonal)", "Badly scaled coefficients"],
    pitfalls=["Dividing by a tiny pivot", "Comparing a double to exactly zero", "Modifying the original matrix when you still need it"],
    ext=["Read the matrix from a file", "Implement LU decomposition", "Compute the determinant", "Use Gauss-Seidel iteration for large systems"],
    real="Circuit analysis, structural trusses, blending, balancing and economic models all reduce to solving simultaneous equations.",
    template=TPL_GAUSS, prep=prep_gauss,
    variants=[
        ("Electrical Mesh Current Solver", "Mesh currents in a three-loop circuit", ["I1", "I2", "I3"], 601),
        ("Truss Joint Force Solver", "Member forces in a simple truss", ["F1", "F2", "F3"], 602),
        ("Crude Blending Problem Solver", "Mix three crude streams to a target", ["Crude A", "Crude B", "Crude C"], 603),
        ("Nutrition Diet Mix Solver", "Combine foods to meet nutrient targets", ["Beans", "Rice", "Fish"], 604),
        ("Chemical Mixture Balance", "Material balance across four tanks", ["Tank1", "Tank2", "Tank3", "Tank4"], 605),
        ("Production Planning Solver", "Machine-hour balance for three products", ["ProductA", "ProductB", "ProductC"], 606),
        ("Traffic Flow Balance", "Vehicle flows at four junctions", ["Flow1", "Flow2", "Flow3", "Flow4"], 607),
        ("Heat Exchanger Network Balance", "Energy balance across three exchangers", ["Q1", "Q2", "Q3"], 608),
        ("Budget Allocation Solver", "Distribute funds across four departments", ["Admin", "Ops", "Research", "Training"], 609),
        ("Input-Output Economic Model", "Sector outputs needed to meet demand", ["Agric", "Industry", "Services"], 610),
    ],
)

# ========================================================================================
# 14. ROOT FINDING (bisection + Newton-Raphson)
# ========================================================================================
TPL_ROOT = r'''
#include <iostream>
#include <cmath>
#include <iomanip>
using namespace std;

double f(double x)  { return @F@; }
double df(double x) { return @DF@; }

int main() {
    cout << "=== @TITLE@ ===\n";
    cout << "Solve f(x) = 0 where x is @VAR@\n";
    double a = @A@, b = @B@;
    cout << fixed << setprecision(6);
    cout << "Search interval: [" << a << ", " << b << "],  f(a) = " << f(a) << ", f(b) = " << f(b) << "\n";
    if (f(a) * f(b) > 0) {
        cout << "No sign change in the interval - bisection cannot start.\n";
        return 1;
    }

    // ---- Bisection ----
    double lo = a, hi = b, mid = 0;
    int bisectIter = 0;
    while (hi - lo > 1e-8 && bisectIter < 200) {
        mid = (lo + hi) / 2.0;
        if (f(lo) * f(mid) <= 0) hi = mid; else lo = mid;
        ++bisectIter;
    }
    double rootBisect = (lo + hi) / 2.0;

    // ---- Newton-Raphson ----
    cout << "\nNewton-Raphson iterations:\n";
    cout << setw(5) << "Iter" << setw(16) << "x" << setw(16) << "f(x)" << "\n";
    double x = (a + b) / 2.0;
    int newtonIter = 0;
    for (; newtonIter < 50; ++newtonIter) {
        double fx = f(x);
        cout << setw(5) << newtonIter << setw(16) << x << setw(16) << fx << "\n";
        if (fabs(fx) < 1e-10) break;
        double d = df(x);
        if (fabs(d) < 1e-14) { cout << "Derivative too small - stopping.\n"; break; }
        x -= fx / d;
    }

    cout << "\nBisection root       : " << rootBisect << "  (" << bisectIter << " iterations)\n";
    cout << "Newton-Raphson root  : " << x << "  (" << newtonIter << " iterations)\n";
    cout << "Difference           : " << scientific << setprecision(2) << fabs(rootBisect - x) << "\n";
    return 0;
}
'''


def prep_root(v):
    t, d, var, F, DF, a, b = v
    return dict(TITLE=t, VAR=var, F=F, DF=DF, A=f"{float(a)}", B=f"{float(b)}")


arch(
    key="root", category="Numerical Methods", level="Intermediate",
    concepts=["functions & <cmath>", "bisection method", "Newton-Raphson method", "convergence tolerance", "scientific/fixed output"],
    ds="Scalar iteration (no containers)",
    time="Bisection O(log((b-a)/tol)); Newton ~ quadratic convergence", space="O(1)",
    problem="Solve an engineering equation: **{title}** - {desc}. Find the root of f(x) = 0 with both the safe bisection method "
            "and the fast Newton-Raphson method, show the iterations and compare the answers.",
    objectives=["Code f(x) and its derivative", "Bracket a root and halve the interval", "Iterate Newton's formula x = x - f/f'", "Compare speed and accuracy"],
    steps=["Check that f(a) and f(b) have opposite signs.", "Bisection: evaluate the midpoint, keep the half that still changes sign, stop when the width < 1e-8.",
           "Newton: start at the midpoint and iterate x = x - f(x)/f'(x) until |f(x)| < 1e-10.", "Guard against a near-zero derivative.", "Print both roots and their difference."],
    tests=["Interval without a sign change", "Starting guess near a flat spot (small derivative)", "Interval whose endpoint is already the root", "Tighter tolerance"],
    pitfalls=["Newton diverging from a bad start", "Using == to compare doubles", "Infinite loops without an iteration cap"],
    ext=["Add the secant method", "Let the user enter the interval", "Plot f(x) with ASCII art", "Solve a system with multi-variable Newton"],
    real="Break-even points, flow velocities, interest rates and equilibrium concentrations are found by numerical root finding.",
    template=TPL_ROOT, prep=prep_root,
    variants=[
        ("Pipe Flow Velocity Root Finder", "Solve a cubic design equation for flow velocity", "velocity", "x*x*x - 2*x - 5", "3*x*x - 2", 2, 3),
        ("Break-even Output Calculator", "Units needed so revenue meets cost", "units produced", "0.02*x*x + 5*x - 4200", "0.04*x + 5", 0, 400),
        ("Population Doubling Time", "Years for a town to double in size", "years", "1000*exp(0.03*x) - 2000", "30*exp(0.03*x)", 0, 50),
        ("Cooling Time to Safe Temperature", "Minutes until a fluid cools to 40 C", "minutes", "25 + 75*exp(-0.1*x) - 40", "-7.5*exp(-0.1*x)", 0, 30),
        ("Projectile Landing Time", "Seconds until a launched flare hits the ground", "seconds", "20 + 15*x - 4.9*x*x", "15 - 9.8*x", 0, 10),
        ("Investment Interest Rate Finder", "Rate needed to grow 1000 to 1500 in 5 years", "annual rate", "1000*pow(1+x,5) - 1500", "5000*pow(1+x,4)", 0, 1),
        ("Square Plot Side Length", "Side of a square plot with 612 square metres", "metres", "x*x - 612", "2*x", 10, 30),
        ("Chemical Equilibrium Solver", "Concentration that satisfies an equilibrium equation", "mol/L", "x*x*x + 4*x*x - 10", "3*x*x + 8*x", 1, 2),
        ("Pump Operating Point", "Intersection of two pump and system curves", "head ratio", "cos(x) - x", "-sin(x) - 1", 0, 1),
        ("Satellite Dish Alignment Angle", "Angle satisfying exp(x) = 4x", "radians", "exp(x) - 4*x", "exp(x) - 4", 0, 1),
    ],
)

# ========================================================================================
# 15. MONTE CARLO RELIABILITY
# ========================================================================================
TPL_MC = r'''
#include <iostream>
#include <vector>
#include <string>
#include <random>
#include <cmath>
#include <iomanip>
using namespace std;

// Exact probability that at least k of the independent components work.
double analytic(const vector<double>& p, int k) {
    int n = static_cast<int>(p.size());
    vector<double> dp(n + 1, 0.0);          // dp[j] = P(exactly j components work)
    dp[0] = 1.0;
    for (double pi : p)
        for (int j = n; j >= 0; --j)
            dp[j] = dp[j] * (1 - pi) + (j > 0 ? dp[j - 1] * pi : 0.0);
    double s = 0;
    for (int j = k; j <= n; ++j) s += dp[j];
    return s;
}

int main() {
    cout << "=== @TITLE@ ===\n";
    const vector<double> p = { @PROBS@ };
    const int n = static_cast<int>(p.size());
    const int k = @K@;
    const int TRIALS = 200000;

    string structure = (k == n) ? "series (all must work)"
                     : (k == 1) ? "parallel (any one is enough)"
                     : to_string(k) + "-out-of-" + to_string(n);
    cout << "Components: " << n << ", structure: " << structure << "\n";
    for (int i = 0; i < n; ++i) cout << "  component " << i + 1 << " reliability = " << p[i] << "\n";

    mt19937 rng(@SEED@);                    // fixed seed => repeatable results
    uniform_real_distribution<double> U(0.0, 1.0);
    int success = 0;
    for (int t = 0; t < TRIALS; ++t) {
        int up = 0;
        for (double pi : p) if (U(rng) < pi) ++up;
        if (up >= k) ++success;
    }

    double est = static_cast<double>(success) / TRIALS;
    double exact = analytic(p, k);
    cout << fixed << setprecision(5);
    cout << "\nMonte Carlo estimate (" << TRIALS << " trials): " << est << "\n";
    cout << "Exact probability                  : " << exact << "\n";
    cout << "Absolute error                     : " << fabs(est - exact) << "\n";
    return 0;
}
'''


def prep_mc(v):
    t, d, probs, k, seed = v
    return dict(TITLE=t, PROBS=", ".join(str(p) for p in probs), K=k, SEED=seed)


arch(
    key="montecarlo", category="Simulation", level="Advanced",
    concepts=["<random> (mt19937, uniform_real_distribution)", "Monte Carlo simulation", "dynamic programming for exact probability", "k-out-of-n systems", "error analysis"],
    ds="vector<double> of component reliabilities; dp vector for exact answer",
    time="Simulation O(T x n); exact O(n^2)", space="O(n)",
    problem="Estimate the reliability of the **{title}**. {desc}. Each component works independently with a known probability. "
            "The system works when at least k components work. Estimate this by simulation and compare it with the exact probability.",
    objectives=["Generate repeatable random numbers with a fixed seed", "Run many random trials", "Compute the exact answer with dynamic programming", "Quantify the simulation error"],
    steps=["Seed `mt19937` so every run gives the same output.", "Per trial, draw U(0,1) for each component and count how many work.", "Count trials where up >= k.",
           "dp[j] = P(exactly j components work) updated component by component.", "Sum dp[k..n] and compare with the simulated fraction."],
    tests=["Reliability 1.0 and 0.0 components", "k = 1 (parallel) and k = n (series)", "Increase TRIALS to see the error shrink", "Change the seed"],
    pitfalls=["Using rand()%100 instead of <random>", "Updating dp in the wrong direction", "Believing a single run is exact"],
    ext=["Report a 95% confidence interval", "Simulate unequal repair times", "Add common-cause failures", "Plot error versus trials"],
    real="Engineers use reliability models for power supply, redundancy design, data centres and safety systems.",
    template=TPL_MC, prep=prep_mc,
    variants=[
        ("Power Supply Reliability", "Three generators, two must run", [0.92, 0.9, 0.88], 2, 701),
        ("Hospital Backup Systems", "Two backup power systems in parallel", [0.95, 0.9], 1, 702),
        ("Series Pipeline Valves", "Four valves that must all work", [0.99, 0.98, 0.97, 0.99], 4, 703),
        ("Data Centre Server Cluster", "Five servers, three needed", [0.97, 0.97, 0.96, 0.96, 0.95], 3, 704),
        ("Aircraft Engine Reliability", "Four engines, two required", [0.99, 0.99, 0.98, 0.98], 2, 705),
        ("Network Link Redundancy", "Three redundant network links", [0.9, 0.85, 0.8], 1, 706),
        ("Solar Panel Array", "Six panels, four needed for the load", [0.93, 0.93, 0.9, 0.9, 0.88, 0.88], 4, 707),
        ("Drilling Rig Pump Reliability", "Three mud pumps, two required", [0.9, 0.9, 0.9], 2, 708),
        ("Security Camera Coverage", "Four cameras, three must be online", [0.96, 0.94, 0.92, 0.9], 3, 709),
        ("Water Treatment Stages", "Three stages that must all operate", [0.98, 0.97, 0.99], 3, 710),
    ],
)

# ========================================================================================
# 16. TEMPLATE RING BUFFER (generic programming)
# ========================================================================================
TPL_RING = r'''
#include <iostream>
#include <array>
#include <vector>
#include <string>
#include <iomanip>
using namespace std;

template <typename T, size_t N>
class RingBuffer {
    array<T, N> data{};
    size_t head = 0, count = 0;
public:
    void push(T v) {
        data[head] = v;
        head = (head + 1) % N;
        if (count < N) ++count;
    }
    size_t size() const { return count; }
    bool full() const { return count == N; }
    double mean() const {
        if (count == 0) return 0.0;
        double s = 0;
        for (size_t i = 0; i < count; ++i) s += data[i];
        return s / count;
    }
    T maxValue() const {
        T m = data[0];
        for (size_t i = 1; i < count; ++i) if (data[i] > m) m = data[i];
        return m;
    }
    T minValue() const {
        T m = data[0];
        for (size_t i = 1; i < count; ++i) if (data[i] < m) m = data[i];
        return m;
    }
};

int main() {
    cout << "=== @TITLE@ ===\n";
    RingBuffer<double, 5> window;
    const double LIMIT = @LIMIT@;
    vector<double> readings = { @DATA@ };

    cout << "Moving window of the last 5 @SENSOR@ readings (unit: @UNIT@), alarm if average > " << LIMIT << "\n\n";
    cout << left << setw(5) << "#" << setw(10) << "Reading" << setw(10) << "Avg"
         << setw(10) << "Max" << "Status\n";
    cout << string(45, '-') << "\n";

    int alarms = 0;
    cout << fixed << setprecision(2);
    for (size_t i = 0; i < readings.size(); ++i) {
        window.push(readings[i]);
        bool alarm = window.full() && window.mean() > LIMIT;
        if (alarm) ++alarms;
        cout << left << setw(5) << i + 1 << setw(10) << readings[i] << setw(10) << window.mean()
             << setw(10) << window.maxValue() << (alarm ? "ALARM" : (window.full() ? "normal" : "warming up")) << "\n";
    }
    cout << "\nAlarms raised: " << alarms << "\n";

    RingBuffer<int, 3> events;                 // same template, different type and size
    for (int e : {4, 9, 2, 7, 5}) events.push(e);
    cout << "Last 3 event counts -> mean " << events.mean() << ", min " << events.minValue()
         << ", max " << events.maxValue() << "\n";
    return 0;
}
'''


def prep_ring(v):
    t, d, sensor, unit, lo, hi, thr, seed = v
    r = rnd(seed)
    data = ", ".join(str(round(r.uniform(lo, hi), 1)) for _ in range(15))
    return dict(TITLE=t, SENSOR=sensor, UNIT=unit, LIMIT=f"{float(thr)}", DATA=data)


arch(
    key="ringbuffer", category="Templates & Generics", level="Advanced",
    concepts=["class templates (typename T, size_t N)", "std::array", "circular indexing with modulo", "moving average", "template instantiation"],
    ds="Fixed-size circular buffer (RingBuffer<T, N>) built on std::array",
    time="push O(1); statistics O(N)", space="O(N) fixed",
    problem="Implement a live monitor for the **{title}**. {desc}. Keep only the most recent 5 readings in a circular buffer, "
            "compute the moving average and maximum, and raise an alarm when the average exceeds a limit. The same template must also work for ints.",
    objectives=["Write a reusable class template", "Overwrite the oldest value with modulo arithmetic", "Compute rolling statistics", "Instantiate the template for two different types"],
    steps=["`data` is a `std::array<T, N>`; `head` points to the next slot to overwrite.", "push: write at head, move head = (head + 1) % N, grow count up to N.",
           "mean/min/max loop over the `count` valid elements.", "Alarm only when the window is full and mean > limit.", "Instantiate `RingBuffer<double,5>` and `RingBuffer<int,3>`."],
    tests=["Fewer readings than the window size", "Exactly N readings", "Constant readings (max = mean)", "Readings just above and below the limit"],
    pitfalls=["Using the buffer before it is full", "Integer division when averaging ints", "Putting template code in a .cpp file (must be visible in header)"],
    ext=["Add median and standard deviation", "Allow a runtime window size with vector", "Add iterators to the buffer", "Log alarms to a file"],
    real="Process control, health monitors, servers and trading systems keep rolling windows of recent measurements.",
    template=TPL_RING, prep=prep_ring,
    variants=[
        ("Reactor Temperature Monitor", "Alarm on high average reactor temperature", "temperature", "C", 60, 110, 90, 801),
        ("Tank Pressure Monitor", "Alarm on high storage tank pressure", "pressure", "kPa", 300, 520, 450, 802),
        ("Pipeline Flow Rate Monitor", "Alarm on high pipeline flow", "flow", "m3/h", 80, 200, 160, 803),
        ("Server CPU Load Monitor", "Alarm on sustained high CPU load", "CPU", "%", 20, 100, 80, 804),
        ("Room Humidity Monitor", "Alarm on high humidity in a store room", "humidity", "%", 30, 95, 75, 805),
        ("Generator Vibration Monitor", "Alarm on high vibration of a generator", "vibration", "mm/s", 1, 9, 6, 806),
        ("Battery Voltage Monitor", "Alarm on abnormal battery voltage", "voltage", "V", 10, 14, 13, 807),
        ("Heart Rate Monitor", "Alarm on elevated average heart rate", "heart rate", "bpm", 60, 130, 100, 808),
        ("Water Level Monitor", "Alarm on a rising tank water level", "water level", "m", 2, 9, 7, 809),
        ("Network Latency Monitor", "Alarm on high average latency", "latency", "ms", 10, 180, 120, 810),
    ],
)

# ========================================================================================
# 17. OPERATOR OVERLOADING (unit-aware quantity class)
# ========================================================================================
TPL_QTY = r'''
#include <iostream>
#include <string>
using namespace std;

class Quantity {
    long long minor;                                  // stored in the smallest unit (no rounding errors)
    static constexpr long long R = @R@;               // minor units per major unit
public:
    Quantity(long long major = 0, long long mnr = 0) : minor(major * R + mnr) {}

    static Quantity fromMinor(long long m) {
        Quantity q;
        q.minor = m;
        return q;
    }

    Quantity operator+(const Quantity& o) const { return fromMinor(minor + o.minor); }
    Quantity operator-(const Quantity& o) const { return fromMinor(minor - o.minor); }
    Quantity operator*(int k) const { return fromMinor(minor * k); }
    Quantity operator/(int k) const { return fromMinor(minor / k); }
    Quantity& operator+=(const Quantity& o) { minor += o.minor; return *this; }

    bool operator<(const Quantity& o) const { return minor < o.minor; }
    bool operator==(const Quantity& o) const { return minor == o.minor; }

    friend ostream& operator<<(ostream& os, const Quantity& q) {
        long long m = q.minor;
        if (m < 0) { os << "-"; m = -m; }
        return os << m / R << " @MAJ@ " << m % R << " @MIN@";
    }
};

int main() {
    cout << "=== @TITLE@ ===\n";
    Quantity a(@AMAJ@, @AMIN@), b(@BMAJ@, @BMIN@);
    int k = @K@;

    cout << "@LA@ = " << a << "\n";
    cout << "@LB@ = " << b << "\n\n";
    cout << "Sum (@LA@ + @LB@)       = " << a + b << "\n";
    cout << "Difference (@LA@ - @LB@) = " << a - b << "\n";
    cout << "Difference (@LB@ - @LA@) = " << b - a << "\n";
    cout << "@LA@ x " << k << "              = " << a * k << "\n";
    cout << "(@LA@ + @LB@) / " << k << "      = " << (a + b) / k << "\n";
    cout << "Larger amount: " << (a < b ? "@LB@" : "@LA@") << "\n";
    cout << "Are they equal? " << (a == b ? "yes" : "no") << "\n";

    Quantity running;
    for (int i = 1; i <= k; ++i) running += a;
    cout << "Running total after " << k << " additions of @LA@ = " << running
         << ((running == a * k) ? "  (matches multiplication)" : "  (MISMATCH)") << "\n";
    return 0;
}
'''


def prep_qty(v):
    t, d, maj, mnr, R, a, b, k, la, lb = v
    return dict(TITLE=t, MAJ=maj, MIN=mnr, R=R, AMAJ=a[0], AMIN=a[1], BMAJ=b[0], BMIN=b[1], K=k, LA=la, LB=lb)


arch(
    key="operators", category="Operator Overloading", level="Intermediate",
    concepts=["operator overloading (+ - * / += < ==)", "friend operator<<", "static factory function", "integer storage to avoid rounding", "const-correctness"],
    ds="Single long long holding the value in the smallest unit",
    time="O(1) per operation", space="O(1)",
    problem="Create a value class for the **{title}**. {desc}. The class stores a major and minor unit, "
            "and objects must be added, subtracted, scaled, divided, compared and printed using natural C++ operators.",
    objectives=["Overload arithmetic and comparison operators", "Overload `<<` as a friend", "Avoid floating-point rounding by storing integers", "Use the class like a built-in type"],
    steps=["Convert (major, minor) to a single count of minor units.", "Implement operators that build a new object via `fromMinor`.", "Provide `operator<` and `operator==` for comparisons.",
           "Format output by dividing/modulo the minor value; handle negatives.", "Test: sum, differences, scaling, averaging and a running `+=` total."],
    tests=["Subtracting a larger from a smaller amount (negative result)", "Dividing by a value that leaves a remainder", "Adding zero", "Multiplying by 0"],
    pitfalls=["Using double for money/units", "Returning references to temporaries", "Forgetting const on operators"],
    ext=["Support unit conversion between classes", "Add operator>> for input", "Template the class on the unit ratio", "Add unary minus"],
    real="Money, weights, distances, volumes and durations should behave like numbers but stay exact - classic value-type design.",
    template=TPL_QTY, prep=prep_qty,
    variants=[
        ("Naira Money Class", "Exact money arithmetic in naira and kobo", "NGN", "kobo", 100, (1250, 75), (430, 50), 3, "Invoice A", "Invoice B"),
        ("Cargo Weight Class", "Parcel weights in kilograms and grams", "kg", "g", 1000, (12, 450), (7, 800), 4, "Parcel A", "Parcel B"),
        ("Road Distance Class", "Route legs in kilometres and metres", "km", "m", 1000, (15, 250), (8, 900), 2, "Leg 1", "Leg 2"),
        ("Fuel Volume Class", "Tank volumes in cubic metres and litres", "m3", "L", 1000, (4, 300), (2, 850), 5, "Tank A", "Tank B"),
        ("Work Duration Class", "Shift lengths in hours and minutes", "hr", "min", 60, (5, 45), (3, 30), 2, "Shift 1", "Shift 2"),
        ("Energy Usage Class", "Plant energy in MWh and kWh", "MWh", "kWh", 1000, (2, 350), (1, 900), 3, "Plant A", "Plant B"),
        ("Pressure Class", "Gauge readings in bar and kPa", "bar", "kPa", 100, (12, 40), (7, 75), 2, "Gauge A", "Gauge B"),
        ("Data Storage Class", "Drive capacities in GB and MB", "GB", "MB", 1024, (20, 512), (7, 900), 4, "Drive A", "Drive B"),
        ("Pipe Length Class", "Pipe lengths in metres and centimetres", "m", "cm", 100, (25, 60), (13, 85), 3, "Pipe A", "Pipe B"),
        ("Dollar Amount Class", "Foreign-currency orders in dollars and cents", "USD", "cents", 100, (980, 45), (120, 80), 6, "Order A", "Order B"),
    ],
)

# ========================================================================================
# 18. HASH TABLE LOOKUP SERVICE (unordered_map)
# ========================================================================================
TPL_HASH = r'''
#include <iostream>
#include <unordered_map>
#include <vector>
#include <string>
#include <algorithm>
#include <iomanip>
using namespace std;

struct Record {
    string name;
    int value;
};

int main() {
    cout << "=== @TITLE@ ===\n";
    unordered_map<string, Record> db;
    vector<pair<string, Record>> seedData = {
        @ROWS@
    };
    for (const auto& p : seedData) db[p.first] = p.second;
    cout << "Loaded " << db.size() << " records\n\n";

    auto show = [&](const string& id) {
        auto it = db.find(id);
        if (it == db.end()) cout << "Lookup " << id << ": NOT FOUND\n";
        else cout << "Lookup " << id << ": " << it->second.name << " | @VAL@ = " << it->second.value << "\n";
    };

    show(seedData[0].first);
    show("@PREFIX@000");

    db[seedData[1].first].value += 10;                     // update in place
    cout << "After update -> ";
    show(seedData[1].first);

    cout << "Erase " << seedData[2].first << ": " << (db.erase(seedData[2].first) ? "done" : "not found") << "\n";
    cout << "Erase again: " << (db.erase(seedData[2].first) ? "done" : "not found") << "\n";
    cout << "Records now: " << db.size() << "\n\n";

    vector<string> keys;
    for (const auto& kv : db) keys.push_back(kv.first);
    sort(keys.begin(), keys.end());                        // hash order is arbitrary, so sort for display

    double sum = 0;
    cout << "Sorted listing:\n";
    for (const auto& k : keys) {
        cout << "  " << left << setw(12) << k << setw(18) << db[k].name << db[k].value << "\n";
        sum += db[k].value;
    }
    cout << fixed << setprecision(2) << "Average @VAL@: " << sum / db.size() << "\n";
    return 0;
}
'''


def prep_hash(v):
    t, d, prefix, val, names, seed = v
    r = rnd(seed)
    used, rows = set(), []
    for n in names:
        while True:
            i = r.randint(100, 999)
            if i not in used:
                used.add(i)
                break
        rows.append(f'{{{q(prefix + str(i))}, {{{q(n)}, {r.randint(1, 60)}}}}}')
    return dict(TITLE=t, PREFIX=prefix, VAL=val, ROWS=",\n        ".join(rows))


arch(
    key="hash", category="STL Containers", level="Intermediate",
    concepts=["std::unordered_map", "struct as mapped value", "find / erase / operator[]", "lambda with capture", "sorting keys for stable output"],
    ds="unordered_map<string, Record> (hash table)",
    time="average O(1) lookup, insert, erase", space="O(n)",
    problem="Implement the **{title}**. {desc}. Records are looked up by a string ID in constant average time. "
            "Support lookup (found / not found), in-place update, deletion and a sorted listing with an average.",
    objectives=["Store records in a hash table keyed by string", "Distinguish found and missing keys using find()", "Update and erase entries", "Produce deterministic output from an unordered container"],
    steps=["Insert seed records with `db[id] = record`.", "Lookup with `db.find(id)` and compare with `end()`.", "Update with `db[id].value += 10`.",
           "`erase` returns 1 when something was removed, 0 otherwise.", "Copy keys to a vector, sort them, then print and average."],
    tests=["Lookup of a missing ID", "Erase the same key twice", "Update an ID that does not exist (operator[] creates it!)", "Very large number of records"],
    pitfalls=["`operator[]` silently inserts missing keys", "Assuming unordered_map keeps insertion order", "Using it when sorted order is needed (use map)"],
    ext=["Add a cache with expiry", "Detect duplicate IDs on load", "Use a custom hash function", "Compare speed with std::map"],
    real="Registration systems, caches, lookup services and inventories rely on hashing for instant access.",
    template=TPL_HASH, prep=prep_hash,
    variants=[
        ("Vehicle Plate Lookup", "Look up registered vehicle owners by plate", "RSU-", "fine units", ["Chike Obi", "Aisha Bello", "Tari Dagogo", "Emeka Nwosu", "Joy Ibeh", "Sani Umar"], 901),
        ("Student Matric Lookup", "Find students by matric number", "CPE/", "credits", ["Ada Eze", "Bayo Ojo", "Chidi Okeke", "Dayo Alli", "Efe Orji", "Fatima Dan"], 902),
        ("Library Member Lookup", "Check members and books borrowed", "LIB-", "books", ["Gbenga Ade", "Hauwa Musa", "Ife Alade", "Jide Okon", "Kemi Ali", "Lola Ibe"], 903),
        ("Staff ID Lookup", "Find staff and leave balances", "STF-", "leave days", ["Musa Dan", "Ngozi Uche", "Obi Chuks", "Peter Pam", "Queen Ita", "Rita Ayo"], 904),
        ("Loyalty Card Lookup", "Shop loyalty points by card number", "LC-", "points", ["Sani Gaya", "Tolu Bank", "Uche Eke", "Vera Lawal", "Wale Aina", "Yemi Cole"], 905),
        ("Hospital Folder Lookup", "Patient folder and visit counts", "HF-", "visits", ["Patient One", "Patient Two", "Patient Three", "Patient Four", "Patient Five", "Patient Six"], 906),
        ("Product Barcode Lookup", "Stock level by barcode", "PRD-", "stock", ["Rice 5kg", "Sugar 1kg", "Milk Tin", "Tea Pack", "Noodles", "Soap Bar"], 907),
        ("Electricity Meter Lookup", "Units consumed by meter number", "MTR-", "units", ["Flat 1A", "Flat 1B", "Flat 2A", "Flat 2B", "Shop 1", "Shop 2"], 908),
        ("Booking Reference Lookup", "Seats on a booking by reference", "BKG-", "seats", ["Lagos Trip", "Abuja Trip", "Kano Trip", "Enugu Trip", "Uyo Trip", "Calabar Trip"], 909),
        ("Asset Tag Lookup", "Equipment value by asset tag", "AST-", "value index", ["Laptop", "Projector", "Printer", "Generator", "Router", "Scanner"], 910),
    ],
)

# ========================================================================================
# 19. PRIORITY-QUEUE SCHEDULER
# ========================================================================================
TPL_PQ = r'''
#include <iostream>
#include <queue>
#include <vector>
#include <string>
#include <iomanip>
using namespace std;

struct Task {
    int id;
    string name;
    int priority;      // 5 = most urgent
    int duration;      // minutes
};

struct ByPriority {
    bool operator()(const Task& a, const Task& b) const {
        if (a.priority != b.priority) return a.priority < b.priority;   // higher priority first
        return a.id > b.id;                                              // earlier arrival first
    }
};

int main() {
    cout << "=== @TITLE@ ===\n";
    vector<Task> tasks = {
        @TASKS@
    };

    priority_queue<Task, vector<Task>, ByPriority> pq;
    for (const auto& t : tasks) pq.push(t);

    cout << left << setw(7) << "Order" << setw(26) << "Task" << setw(10) << "Priority"
         << setw(8) << "Start" << "Finish\n";
    cout << string(58, '-') << "\n";

    int clock = 0, order = 1, urgentCount = 0;
    double urgentPriorityTotal = 0;
    while (!pq.empty()) {
        Task t = pq.top();
        pq.pop();
        int start = clock;
        clock += t.duration;
        cout << left << setw(7) << order++ << setw(26) << t.name << setw(10) << t.priority
             << setw(8) << start << clock << "\n";
        if (t.priority >= 4) { urgentPriorityTotal += clock; ++urgentCount; }
    }

    int c2 = 0;
    double urgentFifoTotal = 0;
    for (const auto& t : tasks) {
        c2 += t.duration;
        if (t.priority >= 4) urgentFifoTotal += c2;
    }

    cout << fixed << setprecision(1);
    cout << "\nTotal time to finish everything: " << clock << " min\n";
    cout << "Urgent tasks (priority >= 4): " << urgentCount << "\n";
    cout << "Average finish time of urgent tasks - priority queue: " << urgentPriorityTotal / urgentCount << " min\n";
    cout << "Average finish time of urgent tasks - first come first served: " << urgentFifoTotal / urgentCount << " min\n";
    return 0;
}
'''


def prep_pq(v):
    t, d, names, seed = v
    r = rnd(seed)
    pr = [r.randint(1, 5) for _ in names]
    if max(pr) < 4:
        pr[3] = 5
    rows = [f'{{{i + 1}, {q(n)}, {pr[i]}, {r.randint(2, 15)}}}' for i, n in enumerate(names)]
    return dict(TITLE=t, TASKS=",\n        ".join(rows))


arch(
    key="pq", category="STL Containers", level="Intermediate",
    concepts=["std::priority_queue", "custom comparator (functor)", "tie-breaking rules", "scheduling metrics", "FCFS vs priority comparison"],
    ds="priority_queue<Task, vector<Task>, ByPriority>",
    time="O(n log n)", space="O(n)",
    problem="Build the **{title}**. {desc}. Jobs arrive with a priority (5 = most urgent) and a duration. "
            "Serve them with a priority queue, ties broken by arrival order, and show how much faster urgent jobs finish than under first-come first-served.",
    objectives=["Write a comparator for std::priority_queue", "Process tasks in urgency order", "Track start and finish times", "Compare against FCFS"],
    steps=["Define `Task` and a comparator: higher priority first, then lower id.", "Push all tasks into the heap.", "Pop one at a time, advancing the clock by its duration.",
           "Record the finish time of urgent tasks (priority >= 4).", "Recompute the same metric in arrival order and compare."],
    tests=["All tasks with the same priority (behaves like FIFO)", "A single task", "Strictly increasing priorities", "Very long low-priority task"],
    pitfalls=["Reversed comparator (priority_queue is a max-heap by `<`)", "Starvation of low-priority tasks", "No tie-breaker, giving unstable order"],
    ext=["Add pre-emption", "Add priority ageing to prevent starvation", "Read tasks from a file", "Add arrival times"],
    real="Ambulance dispatch, triage, CPU schedulers and print servers all choose the next job by priority.",
    template=TPL_PQ, prep=prep_pq,
    variants=[
        ("Emergency Dispatch Scheduler", "Dispatch emergency teams by severity", ["Fire at market", "Road accident", "Medical emergency", "Flood rescue", "Gas leak", "Lost child"], 1001),
        ("Hospital Triage Scheduler", "Treat patients by urgency", ["Chest pain", "Fracture", "Fever", "Cut wound", "Asthma attack", "Routine checkup"], 1002),
        ("Print Queue Priority Scheduler", "Print urgent documents first", ["Exam paper", "Invoice batch", "Lecture notes", "Poster", "Thesis draft", "Memo"], 1003),
        ("CPU Process Scheduler", "Run processes by priority", ["Compile project", "Backup files", "Render video", "Email sync", "Antivirus scan", "Kernel update"], 1004),
        ("IT Support Ticket Scheduler", "Resolve tickets by impact", ["Server down", "Password reset", "Printer jam", "VPN issue", "Slow laptop", "New account"], 1005),
        ("Airport Runway Scheduler", "Sequence flights for the runway", ["Medical flight", "Cargo plane", "Passenger A", "Passenger B", "Private jet", "Training flight"], 1006),
        ("Factory Job Scheduler", "Schedule jobs on one machine", ["Rush order", "Standard batch", "Sample run", "Repair part", "Bulk batch", "Prototype"], 1007),
        ("Delivery Order Scheduler", "Order deliveries by urgency", ["Insulin delivery", "Food order", "Parcel A", "Parcel B", "Document pack", "Furniture"], 1008),
        ("Maintenance Work Scheduler", "Prioritise plant maintenance jobs", ["Leaking valve", "Pump overhaul", "Paint fence", "Boiler check", "Lamp change", "Gauge calibration"], 1009),
        ("Customer Complaint Scheduler", "Handle complaints by severity", ["Billing error", "Safety concern", "Late delivery", "Wrong item", "Rude staff", "Feedback"], 1010),
    ],
)

# ========================================================================================
# 20. FINITE STATE MACHINE
# ========================================================================================
TPL_FSM = r'''
#include <iostream>
#include <vector>
#include <string>
using namespace std;

int main() {
    cout << "=== @TITLE@ ===\n";
    const vector<string> S = { @STATES@ };      // states
    const vector<string> E = { @EVENTS@ };      // events

    // T[state][event] = next state, or -1 when the event is not allowed
    vector<vector<int>> T(S.size(), vector<int>(E.size(), -1));
    @TRANS@

    vector<int> script = { @SCRIPT@ };
    int state = 0;
    int valid = 0, invalid = 0;
    cout << "Start state: " << S[state] << "\n\n";

    for (int ev : script) {
        int next = T[state][ev];
        if (next < 0) {
            cout << "  [" << S[state] << "] + " << E[ev] << " -> INVALID (event ignored)\n";
            ++invalid;
        } else {
            cout << "  [" << S[state] << "] + " << E[ev] << " -> [" << S[next] << "]\n";
            state = next;
            ++valid;
        }
    }

    cout << "\nFinal state: " << S[state] << "\n";
    cout << "Valid transitions: " << valid << ", rejected events: " << invalid << "\n";
    return 0;
}
'''


def prep_fsm(v):
    t, d, states, events, trans, script = v
    S, E = states.split(), events.split()
    lines = []
    for tr in trans.split(";"):
        s, rest = tr.strip().split(":")
        e, nx = rest.split(">")
        lines.append(f"T[{S.index(s)}][{E.index(e)}] = {S.index(nx)};   // {s} --{e}--> {nx}")
    sc = ", ".join(str(E.index(e)) for e in script.split())
    return dict(TITLE=t, STATES=qlist(S), EVENTS=qlist(E), TRANS="\n    ".join(lines), SCRIPT=sc)


arch(
    key="fsm", category="State Machines", level="Intermediate",
    concepts=["finite state machine", "2-D transition table", "enum-like indices", "input validation of events", "table-driven design"],
    ds="vector<vector<int>> transition table (state x event)",
    time="O(1) per event", space="O(S x E)",
    problem="Model the **{title}** as a finite state machine. {desc}. A table defines which events are legal in each state and what the next state is. "
            "Feed a script of events and report each transition, rejecting illegal events.",
    objectives=["Define states and events", "Build a transition table with -1 for illegal moves", "Process an event script", "Count valid and rejected events"],
    steps=["List state names and event names (their index is their id).", "Create the table filled with -1.", "Set `T[state][event] = next` for every legal transition.",
           "For each scripted event look up the table; -1 means ignore and report it.", "Print the final state and counts."],
    tests=["Script that only contains illegal events", "Script that returns to the start state", "Two events in a row that are both legal", "Empty script"],
    pitfalls=["Mixing up row and column order in the table", "Not handling illegal events", "Hard-coding transitions with deep if/else chains"],
    ext=["Add actions run on entry/exit", "Read the table from a file", "Add timeouts", "Draw the state diagram with Graphviz output"],
    real="Vending machines, ATMs, elevators, order workflows and network protocols are all state machines.",
    template=TPL_FSM, prep=prep_fsm,
    variants=[
        ("Vending Machine Controller", "Coin, selection and dispensing states",
         "Idle HasMoney Dispensing", "Coin Select Refund Done",
         "Idle:Coin>HasMoney;HasMoney:Coin>HasMoney;HasMoney:Select>Dispensing;HasMoney:Refund>Idle;Dispensing:Done>Idle",
         "Select Coin Select Done Coin Refund Done"),
        ("Online Order Lifecycle", "From created to delivered or cancelled",
         "Created Paid Shipped Delivered Cancelled", "Pay Ship Deliver Cancel",
         "Created:Pay>Paid;Created:Cancel>Cancelled;Paid:Ship>Shipped;Paid:Cancel>Cancelled;Shipped:Deliver>Delivered",
         "Ship Pay Ship Cancel Deliver"),
        ("Elevator Door Controller", "Door opening, open and closing logic",
         "Closed Opening Open Closing", "Press Done Obstacle Timeout",
         "Closed:Press>Opening;Opening:Done>Open;Open:Timeout>Closing;Closing:Done>Closed;Closing:Obstacle>Opening",
         "Press Done Timeout Obstacle Done Timeout Done Obstacle"),
        ("Turnstile Controller", "Locked and unlocked turnstile gate",
         "Locked Unlocked", "Coin Push",
         "Locked:Coin>Unlocked;Locked:Push>Locked;Unlocked:Coin>Unlocked;Unlocked:Push>Locked",
         "Push Coin Coin Push Push"),
        ("Traffic Light Controller", "Red, green, yellow and fault flashing",
         "Red Green Yellow Flashing", "Timer Fault Reset",
         "Red:Timer>Green;Green:Timer>Yellow;Yellow:Timer>Red;Red:Fault>Flashing;Green:Fault>Flashing;Yellow:Fault>Flashing;Flashing:Reset>Red",
         "Timer Timer Fault Timer Reset Timer"),
        ("ATM Session Controller", "Card insertion, PIN and cash withdrawal",
         "Idle CardIn Authenticated Dispensing", "InsertCard EnterPin Withdraw TakeCash Eject",
         "Idle:InsertCard>CardIn;CardIn:EnterPin>Authenticated;CardIn:Eject>Idle;Authenticated:Withdraw>Dispensing;Authenticated:Eject>Idle;Dispensing:TakeCash>Authenticated",
         "InsertCard Withdraw EnterPin Withdraw TakeCash Eject"),
        ("Document Approval Workflow", "Draft, review, approve or reject",
         "Draft InReview Approved Rejected", "Submit Approve Reject Revise",
         "Draft:Submit>InReview;InReview:Approve>Approved;InReview:Reject>Rejected;Rejected:Revise>Draft",
         "Approve Submit Reject Revise Submit Approve"),
        ("Support Ticket Lifecycle", "Open, assigned, resolved, closed",
         "Open Assigned Resolved Closed", "Assign Resolve Reopen Close",
         "Open:Assign>Assigned;Assigned:Resolve>Resolved;Resolved:Reopen>Open;Resolved:Close>Closed",
         "Resolve Assign Resolve Reopen Assign Resolve Close Reopen"),
        ("Washing Machine Controller", "Fill, wash and spin cycle",
         "Idle Filling Washing Spinning", "Start Full Cycle Stop",
         "Idle:Start>Filling;Filling:Full>Washing;Washing:Cycle>Spinning;Spinning:Stop>Idle;Washing:Stop>Idle",
         "Full Start Full Cycle Stop Start Stop"),
        ("Parking Gate Controller", "Ticket scan, passing and lock-down",
         "Closed Open Locked", "TicketScan CarPassed Timeout Lock Unlock",
         "Closed:TicketScan>Open;Open:CarPassed>Closed;Open:Timeout>Closed;Closed:Lock>Locked;Locked:Unlock>Closed",
         "CarPassed TicketScan Timeout Lock TicketScan Unlock TicketScan CarPassed"),
    ],
)


# ========================================================================================
# CATALOGUE BUILDER
# ========================================================================================
TOKEN = re.compile(r"@[A-Z0-9_]+@")


def build_catalog():
    items, n = [], 0
    for a in ARCHS:
        for v in a["variants"]:
            n += 1
            subs = a["prep"](v)
            body = a["template"].strip("\n")
            for k, val in subs.items():
                body = body.replace(f"@{k}@", str(val))
            left = TOKEN.findall(body)
            if left:
                raise ValueError(f"Unreplaced placeholders {left} in project {n} ({v[0]})")
            header = (f"// P{n:03d} - {v[0]}\n// {v[1]}\n// Category: {a['category']} | Level: {a['level']}\n"
                      f"// Build: g++ -std=c++17 -O2 main.cpp -o main\n\n")
            items.append(dict(id=f"P{n:03d}", n=n, title=v[0], desc=v[1], category=a["category"], level=a["level"],
                              arch=a["key"], concepts=a["concepts"], time=a["time"], space=a["space"],
                              code=header + body + "\n", spec=a))
    return items


# Where each project family belongs in the CPE 661 course outline (chapter numbers)
COURSE_CHAPTER = {
    "inventory": 2, "bank": 2, "grades": 2, "payroll": 2, "text": 2, "operators": 2, "fsm": 3, "gauss": 3, "root": 3,
    "montecarlo": 4, "linkedlist": 5, "ringbuffer": 5, "queue": 6, "stack": 6, "pq": 6, "bst": 7, "dijkstra": 8,
    "hash": 9, "sorting": 10, "file": 11,
}
