# Collevo — Student Academic Networking Platform

> **Chanakya University, Bangalore** • School of Engineering  
> **Course:** Data Structures and Algorithms (Formative Assessment: Mini Project)  
> **Academic Year:** 2026–27 | III Semester, B.Tech. [EVE]  
> **Faculty Guide:** Prof. Nitish Hegde

---

## 📌 Project Overview

**Collevo** is an academic networking platform designed for Chanakya University students to discover peers across departments, establish academic connections, share research insights, and collaborate on projects.

Unlike conventional platforms that delegate network logic to SQL databases, Collevo executes all core social algorithms directly in memory using **custom fundamental data structures implemented from scratch in pure Python**.

---

## 👥 Team Members

| Name | Registration Number | Branch |
| :--- | :--- | :--- |
| **Nishchay Kumar** | `25UG00756` | B.Tech [EVE] |
| **Naveen Kumar** | `25UG00419` | B.Tech [EVE] |
| **M. Navaneet** | `25UG00533` | B.Tech [EVE] |
| **K. Varchas** | `25UG00504` | B.Tech [EVE] |

---

## 🏗️ Data Structures Implemented From Scratch

Collevo does not use external graph libraries, heap modules, or trie packages. All data structures are built from first principles in `collevo/backend/core/`:

1. **Custom Hash Table (`hash_table.py`)**: Separate chaining collision resolution with dynamic bucket indexing for $O(1)$ expected user profile lookups and authentication.
2. **Social Network Graph (`graph.py`)**: Adjacency list representation using dictionaries of sets. Computes mutual connections, connection invitations, and network relationships.
3. **Breadth-First Search (BFS) & Linked Queue (`queue_ds.py`)**: Explores connection frontiers level-by-level to compute exact degrees of separation (1st, 2nd, 3rd degree) and reconstruct shortest connection chains.
4. **Binary Max-Heap (`heap.py`)**: Complete binary tree backed by an array. Uses Floyd's $O(n)$ `build_heap` algorithm and $O(\log n)$ extraction to order post feeds newest-first across all friends without sorting the full database.
5. **Multi-Way Prefix Trie (`trie.py`)**: Character-tree structure for live autocomplete search across student usernames and display names in $O(L)$ time.
6. **LIFO Navigation Stack (`stack.py`)**: Tracks profile navigation history allowing back navigation.

---

## ⚡ Tech Stack

- **Core Algorithms:** Pure Python 3 (RAM-resident data structures)
- **Backend API:** FastAPI, Uvicorn (ASGI), JWT Bearer Authentication (HS256)
- **Persistence Layer:** SQLite (`collevo.db` with 6 relational tables) for zero data loss across reboots
- **Frontend SPA:** React 18, Vite, Modern Tech / SaaS design system, Lucide Icons

---

## 🚀 Quickstart Guide

### 1. Backend Service
```bash
cd collevo/backend
pip install -r requirements.txt  # or: pip install fastapi uvicorn pydantic python-jose
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```
Interactive API documentation will be available at: `http://localhost:8000/docs`

### 2. Frontend Web Application
```bash
cd collevo/frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

### 3. Run DSA Validation Test Suite
```bash
python test_dsa_suite.py
```

---

## 📄 Academic Project Report

The complete 11-page formal academic report is available in the `report/` directory:
- **PDF Report:** `report/Collevo_Academic_Project_Report.pdf`
- **Markdown Source:** `report/PROJECT_REPORT_V2.md`
