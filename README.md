# Installation & Running Steps

### **1. Clone the Repository**

```bash
git clone https://github.com/gokul2003g/digital_wellness.git
cd digital_wellness
```

---

### **2. Create & Activate Virtual Environment (uv)**

Create env:

```bash
uv venv
```

Activate:

**Linux / macOS:**

```bash
source .venv/bin/activate
```

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

---

### **3. Install Dependencies**

```bash
uv pip install -r requirements.txt
```

This installs Flask + SQLAlchemy and everything needed.

---

### **4. Run the Application**

```bash
python app.py
```

You should see:

```
Running on http://127.0.0.1:5000
```

Open this in your browser:

👉 **[http://127.0.0.1:5000](http://127.0.0.1:5000)**
