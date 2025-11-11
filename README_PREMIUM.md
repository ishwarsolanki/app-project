# 💎 Premium Budget Manager

A modern, professional finance management application built with Streamlit. Features advanced analytics, beautiful charts, and a premium user interface.

## ✨ Features

### Dashboard
- **Real-time metrics** - Income, Expense, Balance, Savings Rate
- **Interactive charts** - Expense breakdown (donut), daily cash flow (line chart)
- **Recent transactions** - Quick view of latest activity
- **Smart filters** - Date range, category, and search

### Analytics
- **Category breakdown** - Bar charts for expenses and income by category
- **Monthly trends** - Line chart showing income vs expense over time
- **Statistics** - Total transactions, average expense, maximum expense
- **Visual insights** - Beautiful Plotly interactive charts

### Transaction Management
- **Add transactions** - Easy form to record income/expense
- **View history** - Table or timeline view of all transactions
- **Search & filter** - Find transactions by date, category, or note
- **Category management** - Create, edit, delete custom categories

### Settings & Configuration
- **Budget limits** - Set monthly spending limits per category
- **Category colors** - Customize category colors for better visualization
- **Data export** - Export transactions to CSV or Excel
- **Network access** - Access from other devices on the same WiFi

### Advanced Features
- **Multi-category support** - Organize expenses across 9+ default categories
- **Color-coded transactions** - Each category has a unique color
- **Responsive design** - Works on desktop, tablet, and mobile
- **Local data** - All data stored securely in SQLite database

## 🚀 Quick Start

### Installation

1. **Install Python** (3.8 or newer)

2. **Create virtual environment** (optional but recommended):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

### Running the App

**Option 1: Double-click the batch file**
```
run_premium.bat
```

**Option 2: Command line with custom port**
```powershell
.\run_premium.bat 8080
```

**Option 3: Direct Streamlit command**
```powershell
streamlit run premium_app.py --server.address 0.0.0.0 --server.port 8501
```

The app will open automatically. Access it at:
- **Local:** http://localhost:8501
- **LAN:** http://{your-ip}:8501

## 📊 Pages Overview

### 💎 Dashboard
- Monthly income, expense, and balance summary
- Savings rate calculation
- Expense breakdown by category (donut chart)
- Daily cash flow trend (line chart)
- Recent transactions list
- Category and date filters

### ➕ Add Transaction
- Quick transaction entry form
- Date picker
- Transaction type selector (Income/Expense)
- Amount input with currency
- Category selection
- Optional notes/description
- Instant confirmation

### 📊 Analytics
- Expense by category (bar chart)
- Income by category (bar chart)
- Monthly trend comparison (dual line chart)
- Statistical summary (count, average, maximum)
- Comprehensive financial overview

### 📚 History
- All transactions in chronological order
- Table view with sortable columns
- Timeline view with visual cards
- Category and note filters
- Search functionality
- Download filtered results

### ⚙️ Settings
- **Categories Tab**
  - Add custom categories
  - Set emoji and color for each
  - Delete unused categories
  
- **Budget Tab**
  - Set monthly spending limits
  - Monitor budget usage
  - Real-time limit validation
  
- **Export Tab**
  - Download as CSV
  - Download as Excel (.xlsx)
  - Backup all transactions

## 🎨 UI/UX Features

- **Modern gradient design** - Purple and blue color scheme
- **Responsive layout** - Adapts to any screen size
- **Interactive charts** - Hover details, zoom, pan
- **Custom styling** - Professional buttons, cards, and inputs
- **Smooth animations** - Transitions and confirmations
- **Accessibility** - Clear labels and intuitive navigation

## 💾 Data Storage

All data is stored locally in `budget.db` SQLite database:
- **Categories** - Custom expense/income categories
- **Transactions** - All financial records with metadata
- **Settings** - User preferences and configurations
- **Goals** - Future feature for savings goals

## 🌐 Network Access

### Access from another device on WiFi:

1. Note the IP shown in Settings → Network Access
2. On your phone/tablet, open browser
3. Visit: `http://{IP}:8501`
4. Start tracking expenses from anywhere!

### Troubleshooting:
- Ensure both devices on same WiFi
- Check Windows Firewall (allow Python/Streamlit)
- Try disabling VPN if having issues
- For corporate WiFi, you may need to use localhost only

## 📈 Default Categories

- 💸 Income
- 🍽️ Food & Dining
- 🚌 Transport
- 🛍️ Shopping
- 🧾 Bills & Utilities
- 🩺 Health & Fitness
- 🎬 Entertainment
- 🏦 Savings
- 📦 Other

## 🔧 Configuration

### Environment Variables
```
PORT=8501                           # Custom port
STREAMLIT_SERVER_PORT=8501          # Alternative port setting
STREAMLIT_SERVER_ADDRESS=0.0.0.0   # Server address
```

### Database Location
Default: `budget.db` in the app directory

### Customize Colors
Edit the hex color codes in the database to match your preference.

## 📱 Supported Platforms

- ✅ Windows (Tested on Windows 10/11)
- ✅ macOS (Streamlit supported)
- ✅ Linux (Streamlit supported)
- ✅ Mobile browsers (via LAN access)

## 🛡️ Security & Privacy

- **Local storage** - No cloud sync, all data stays on your device
- **No tracking** - No analytics or user tracking
- **Open source** - Transparent code you can audit
- **SQLite** - Robust, reliable local database

## 📝 License

Open source - feel free to modify and distribute

## 🤝 Contributing

Found a bug or have a feature request? Feel free to open an issue or submit a pull request!

## 📞 Support

For issues, questions, or suggestions:
1. Check the troubleshooting section above
2. Review the code comments
3. Create an issue on GitHub

---

**Made with ❤️ using Streamlit**
