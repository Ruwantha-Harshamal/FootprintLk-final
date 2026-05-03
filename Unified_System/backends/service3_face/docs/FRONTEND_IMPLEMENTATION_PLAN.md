# Frontend Implementation Plan - FootprintLK
**Date:** March 8, 2026  
**Product Name:** FootprintLK  
**Status:** Ready to Build 🚀

---

## ✅ **Confirmed Decisions**

| Decision | Choice |
|----------|--------|
| **Framework** | Next.js 16 + TypeScript |
| **UI Library** | shadcn/ui + Radix UI |
| **Styling** | Tailwind CSS v4 (already installed) |
| **State Management** | React Query + Zustand |
| **Charts** | Recharts |
| **Forms** | React Hook Form + Zod |
| **Authentication** | NextAuth.js (JWT + Session) |
| **Theme** | Dark Mode (with light mode support) |
| **Folder Structure** | Feature-based (modules/) |
| **Primary Module** | Module 3 - Image Search (Face Recognition) |

---

## 📁 **New Folder Structure**

```
frontend/
├── src/
│   ├── app/                          # Next.js App Router
│   │   ├── (auth)/                   # Auth routes group
│   │   │   ├── login/
│   │   │   ├── register/
│   │   │   └── layout.tsx
│   │   ├── (dashboard)/              # Protected dashboard routes
│   │   │   ├── dashboard/            # Main dashboard
│   │   │   ├── breach-detection/     # Module 1 (future)
│   │   │   ├── social-media/         # Module 2 (future)
│   │   │   ├── image-search/         # Module 3 (PRIORITY)
│   │   │   ├── risk-scoring/         # Module 4 (future)
│   │   │   └── layout.tsx            # Dashboard layout
│   │   ├── api/                      # API routes (auth, proxy)
│   │   │   └── auth/
│   │   ├── page.tsx                  # Landing page
│   │   ├── layout.tsx                # Root layout
│   │   └── globals.css
│   │
│   ├── modules/                      # Feature modules
│   │   ├── image-search/             # Module 3 - PRIORITY
│   │   │   ├── components/
│   │   │   │   ├── ImageUploader.tsx
│   │   │   │   ├── ImagePreview.tsx
│   │   │   │   ├── SearchResults.tsx
│   │   │   │   ├── SimilarityCard.tsx
│   │   │   │   └── FaceComparisonSlider.tsx
│   │   │   ├── hooks/
│   │   │   │   ├── useImageSearch.ts
│   │   │   │   └── useImageUpload.ts
│   │   │   ├── services/
│   │   │   │   └── imageSearchApi.ts
│   │   │   └── types/
│   │   │       └── index.ts
│   │   │
│   │   ├── breach-detection/         # Module 1 (placeholder)
│   │   ├── social-media/             # Module 2 (placeholder)
│   │   └── risk-scoring/             # Module 4 (placeholder)
│   │
│   ├── shared/                       # Shared resources
│   │   ├── components/
│   │   │   ├── ui/                   # shadcn/ui components
│   │   │   ├── layout/
│   │   │   │   ├── Navbar.tsx
│   │   │   │   ├── Sidebar.tsx
│   │   │   │   ├── Footer.tsx
│   │   │   │   └── DashboardLayout.tsx
│   │   │   ├── charts/
│   │   │   │   ├── RiskGauge.tsx
│   │   │   │   ├── ExposureTimeline.tsx
│   │   │   │   └── PlatformDistribution.tsx
│   │   │   └── common/
│   │   │       ├── LoadingSpinner.tsx
│   │   │       ├── ErrorBoundary.tsx
│   │   │       └── EmptyState.tsx
│   │   │
│   │   ├── hooks/
│   │   │   ├── useAuth.ts
│   │   │   ├── useTheme.ts
│   │   │   └── useToast.ts
│   │   │
│   │   ├── services/
│   │   │   ├── api.ts               # Axios instance
│   │   │   └── authService.ts
│   │   │
│   │   ├── store/
│   │   │   ├── authStore.ts         # Zustand store
│   │   │   └── themeStore.ts
│   │   │
│   │   ├── types/
│   │   │   ├── api.ts
│   │   │   ├── auth.ts
│   │   │   └── common.ts
│   │   │
│   │   └── utils/
│   │       ├── cn.ts                # Tailwind merge utility
│   │       ├── validators.ts
│   │       └── formatters.ts
│   │
│   ├── middleware.ts                 # Next.js middleware (auth)
│   └── config/
│       ├── api.config.ts
│       └── site.config.ts
│
├── public/
│   ├── logo.svg
│   ├── favicon.ico
│   └── images/
│
├── .env.local                        # Environment variables
├── .env.example
├── components.json                   # shadcn/ui config
└── package.json
```

---

## 🎨 **Design System - FootprintLK**

### **Color Palette (Dark Mode Primary)**

```css
/* Dark Mode Theme */
--background: 0 0% 3.9%;              /* Almost black */
--foreground: 0 0% 98%;               /* Almost white text */
--card: 0 0% 6%;                      /* Slightly lighter than bg */
--primary: 217 91% 60%;               /* Security Blue */
--primary-foreground: 0 0% 100%;
--destructive: 0 84% 60%;             /* Alert Red */
--warning: 38 92% 50%;                /* Warning Orange */
--success: 142 76% 36%;               /* Success Green */
--muted: 0 0% 15%;
--border: 0 0% 14.9%;
--accent: 217 91% 60%;                /* Blue accent */
```

### **Typography**
- **Headings:** Geist Sans (already installed)
- **Body:** Geist Sans
- **Code/Mono:** Geist Mono

### **Component Style**
- Modern minimalist with dark theme
- Glassmorphism effects for cards
- Subtle gradients and glows
- Security-focused (blue accents)

---

## 📦 **Dependencies to Install**

```bash
# UI Components & Styling
npx shadcn-ui@latest init
npx shadcn-ui@latest add button card input label textarea select dialog dropdown-menu avatar badge progress separator tabs

# Icons
npm install lucide-react

# State Management & Data Fetching
npm install @tanstack/react-query axios zustand

# Forms & Validation
npm install react-hook-form @hookform/resolvers zod

# Authentication
npm install next-auth bcryptjs
npm install -D @types/bcryptjs

# Charts
npm install recharts

# Utilities
npm install clsx tailwind-merge date-fns

# Image Handling
npm install react-dropzone react-image-crop

# Dev Dependencies
npm install -D prettier eslint-config-prettier
```

---

## 🔐 **Authentication System**

### **Technology Stack**
- **NextAuth.js v5** (Auth.js) - Standard authentication
- **JWT Tokens** - Secure session management
- **bcryptjs** - Password hashing
- **Database:** SQLite (align with existing backend)

### **Features**
- ✅ User registration with email verification
- ✅ Secure login with JWT
- ✅ Password reset flow
- ✅ Session management
- ✅ Protected routes (middleware)
- ✅ Role-based access (user/admin)

### **User Schema**
```typescript
interface User {
  id: string;
  email: string;
  name: string;
  password_hash: string;
  role: 'user' | 'admin';
  created_at: Date;
  last_login?: Date;
}
```

---

## 🚀 **Phase 1: Module 3 - Image Search (Priority)**

### **Features to Build**

#### 1. **Image Upload Interface**
```typescript
// Components:
- ImageUploader (drag-and-drop zone)
- ImagePreview (show uploaded image)
- CropTool (optional face cropping)
- UploadProgress (real-time upload status)
```

**UI Elements:**
- Drag-and-drop zone with Dropzone
- File validation (jpg, png, max 5MB)
- Image preview before search
- "Search" button

#### 2. **Search Results Display**
```typescript
// Components:
- SearchResults (grid/list view)
- SimilarityCard (individual result)
- FaceComparisonSlider (side-by-side comparison)
- SourceInfo (website metadata)
```

**Result Card Shows:**
- Matched face thumbnail
- Similarity percentage (confidence)
- Source website URL
- Date found
- Quick actions (view, report, export)

#### 3. **Face Comparison View**
- Side-by-side image comparison
- Similarity score visualization
- Face bounding boxes
- Download/export options

#### 4. **Search History**
- List of previous searches
- Timestamp
- Result count
- Re-run search option

---

## 🔌 **API Integration**

### **Backend Endpoints (Flask)**

```typescript
// Existing Flask Backend: User/backend/app.py
BASE_URL = 'http://localhost:5000' // or your port

Endpoints to integrate:
POST   /api/search          - Upload image and search
GET    /api/history         - Get search history
GET    /api/result/:id      - Get specific result
DELETE /api/result/:id      - Delete result
GET    /api/stats           - Get system stats
```

### **API Service Layer**

```typescript
// src/shared/services/api.ts
import axios from 'axios';

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor (add auth token)
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor (error handling)
api.interceptors.response.use(
  (response) => response,
  (error) => {
    // Handle 401 (unauthorized)
    if (error.response?.status === 401) {
      // Redirect to login
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);
```

---

## 📱 **Page Structure**

### **1. Landing Page (`/`)**
```
┌─────────────────────────────────────────┐
│           Navbar (FootprintLK)          │
├─────────────────────────────────────────┤
│                                         │
│   🔒 Find Your Digital Footprint        │
│   Discover where your images appear     │
│   online                                │
│                                         │
│   [Get Started] [Learn More]           │
│                                         │
│   Features:                             │
│   • Face Recognition Search             │
│   • Privacy Exposure Analysis           │
│   • Secure & Confidential               │
│                                         │
└─────────────────────────────────────────┘
```

### **2. Dashboard (`/dashboard`)**
```
┌────────┬────────────────────────────────┐
│        │  Welcome, User                 │
│ Sidebar│  [Profile] [Logout]            │
│        ├────────────────────────────────┤
│ • Home │                                │
│ • Image│  Risk Score: 65/100 ⚠️         │
│   Search                                │
│ • History                              │
│ • Settings│  Recent Scans (3)           │
│        │  [View All]                    │
│        │                                │
│ (Future)│  Quick Actions:               │
│ • Breach│  [New Image Search]           │
│ • Social│  [View Report]                │
│ • Risk  │                                │
│        │                                │
└────────┴────────────────────────────────┘
```

### **3. Image Search Page (`/dashboard/image-search`)**
```
┌─────────────────────────────────────────┐
│  📸 Image Search                        │
├─────────────────────────────────────────┤
│                                         │
│  ┌───────────────────────────────────┐ │
│  │   Drop your image here            │ │
│  │   or click to upload              │ │
│  │                                   │ │
│  │   [📁 Browse Files]               │ │
│  └───────────────────────────────────┘ │
│                                         │
│  Supported: JPG, PNG (max 5MB)          │
│                                         │
│  ─────────────────────────────────────  │
│                                         │
│  Recent Searches (3):                   │
│  • Search 1 - 2 results (2 mins ago)   │
│  • Search 2 - 0 results (1 hour ago)   │
│  • Search 3 - 5 results (yesterday)    │
│                                         │
└─────────────────────────────────────────┘
```

### **4. Search Results Page**
```
┌─────────────────────────────────────────┐
│  🔍 Search Results (5 matches found)    │
├─────────────────────────────────────────┤
│  Uploaded Image    [Export PDF] [Share] │
│  ┌──────┐                               │
│  │ Face │                               │
│  └──────┘                               │
│                                         │
│  Similar Faces:                         │
│                                         │
│  ┌────────┬─────────────────────────┐  │
│  │ Image  │ 98% Match               │  │
│  │ [VIEW] │ Source: example.com     │  │
│  │        │ Date: Mar 1, 2026       │  │
│  └────────┴─────────────────────────┘  │
│                                         │
│  ┌────────┬─────────────────────────┐  │
│  │ Image  │ 87% Match               │  │
│  │ [VIEW] │ Source: social.com      │  │
│  │        │ Date: Feb 15, 2026      │  │
│  └────────┴─────────────────────────┘  │
│                                         │
└─────────────────────────────────────────┘
```

---

## 🎯 **Implementation Steps**

### **Phase 1A: Setup & Foundation (Day 1)**
- [x] Create implementation plan ✅
- [ ] Install all dependencies
- [ ] Initialize shadcn/ui
- [ ] Set up folder structure
- [ ] Configure environment variables
- [ ] Create base components (Button, Card, Input)

### **Phase 1B: Authentication (Day 2)**
- [ ] Set up NextAuth.js
- [ ] Create auth API routes
- [ ] Build login page
- [ ] Build registration page
- [ ] Implement protected route middleware
- [ ] Create auth context/store

### **Phase 1C: Layout & Navigation (Day 2-3)**
- [ ] Build dark mode theme system
- [ ] Create Navbar component
- [ ] Create Sidebar component
- [ ] Create Dashboard layout
- [ ] Implement responsive design

### **Phase 1D: Image Search Module (Day 3-5)**
- [ ] Create ImageUploader component
- [ ] Implement drag-and-drop
- [ ] Build image preview
- [ ] Create search API service
- [ ] Build SearchResults component
- [ ] Create SimilarityCard component
- [ ] Implement face comparison slider
- [ ] Add loading states
- [ ] Add error handling

### **Phase 1E: Search History (Day 5)**
- [ ] Build history page
- [ ] Create history API service
- [ ] Implement pagination
- [ ] Add search filters

### **Phase 1F: Testing & Polish (Day 6)**
- [ ] Test all flows
- [ ] Fix responsive issues
- [ ] Add animations/transitions
- [ ] Optimize performance
- [ ] Add documentation

---

## 🔧 **Environment Variables**

Create `.env.local`:
```bash
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:5000
NEXT_PUBLIC_ADMIN_API_URL=http://localhost:5001

# NextAuth Configuration
NEXTAUTH_SECRET=your-secret-key-here
NEXTAUTH_URL=http://localhost:3000

# Database (if using Next.js API routes)
DATABASE_URL=sqlite:../data/database/face_recognition.db

# Feature Flags
NEXT_PUBLIC_ENABLE_BREACH_MODULE=false
NEXT_PUBLIC_ENABLE_SOCIAL_MODULE=false
NEXT_PUBLIC_ENABLE_RISK_MODULE=false

# File Upload
NEXT_PUBLIC_MAX_FILE_SIZE=5242880  # 5MB
NEXT_PUBLIC_ALLOWED_TYPES=image/jpeg,image/png,image/jpg
```

---

## 📊 **Metrics to Track**

```typescript
interface Analytics {
  totalSearches: number;
  avgMatchesPerSearch: number;
  avgConfidenceScore: number;
  uniqueUsers: number;
  avgSearchTime: number;
}
```

---

## 🚀 **Future Phases (Modules 1, 2, 4)**

### **Phase 2: Risk Scoring Dashboard (Module 4)**
- Aggregate data from all modules
- Display unified risk score
- Recommendations engine
- Historical tracking

### **Phase 3: Data Breach Detection (Module 1)**
- Email/phone breach search
- HaveIBeenPwned integration
- Leaked credential display
- Password strength checker

### **Phase 4: Social Media Exposure (Module 2)**
- Platform profile search
- Cross-platform correlation
- Network graph visualization
- Privacy settings recommendations

---

## ✅ **Ready to Start?**

I will now:

1. ✅ Create `.env.example`
2. ✅ Install all dependencies
3. ✅ Initialize shadcn/ui with dark theme
4. ✅ Create folder structure
5. ✅ Build authentication system
6. ✅ Create layout components
7. ✅ Implement Module 3 (Image Search)
8. ✅ Test and document

**Should I proceed with Phase 1A (Setup & Foundation)?** 🚀
