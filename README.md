# CBRE Universal Property Platform

A comprehensive real estate mapping platform for brokers and property professionals with 3D visualization and intelligent route planning.

## 🚀 Quick Start

### **Local Server (Recommended)**
```bash
python3 -m http.server 8000
```
Then open: **http://localhost:8000/index.html**

### **Simple File Open**
Open **`index.html`** in your browser (may have limited features)

---

## ✨ Features

### **Multi-Category Support**
- 🏘️ Residential
- 🏢 Commercial
- 🏬 Retail
- 🏭 Industrial
- 📦 Warehouse
- 🌾 Land

### **3D View** 🆕
- 🏙️ Google Maps 3D buildings with tilt view
- Automatically enabled when viewing routes
- Toggle 45° perspective view
- Real building heights and textures

### **Nearby Search**
- 🎓 Schools within 2km
- 🏥 Hospitals within 2km
- 🚇 Metro/Transit stations within 2km
- Distance calculation (km + meters)
- One-click directions from property
- **Auto 3D view** when calculating routes
- Quick access from property cards

### **Route Planning**
- GPS "Use My Current Location"
- 4 travel modes: 🚗 🚶 🚇 🚴
- Visual route summary panel
- Distance and duration display
- Automatic 3D tilt for better visualization

### **Map Controls** (Top Bar)
- 🎯 Show All Properties - Fit all markers in view
- 🔄 Reset View - Return to default position
- 🚦 Traffic Layer - Real-time traffic overlay
- 🏙️ 3D View - Toggle tilted perspective

### **Property Management**
- Interactive map with custom markers
- Dynamic filters per category
- Search across all properties
- Property detail panels
- Favorites system
- Share functionality

---

## 📁 Project Structure

```
geoMapper/
├── index.html              ← Main Application
├── config.js               ← Google Maps API configuration
├── data/
│   └── properties_data.js  ← Property listings
├── docs/                   ← Documentation (see below)
└── README.md               ← This file
```

---

## 🎯 Quick Workflows

### **Find Properties Near Schools with 3D View**
1. Browse properties in the left panel
2. Click **"📍 Nearby"** button on any property card
3. Select **"🎓 Schools Nearby"**
4. Blue markers show schools within 2km
5. Click school marker → see distance + rating
6. Click **"🚗 Get Directions"** → route appears in **3D view**

### **Plan Property Visit in 3D**
1. Click property card to select
2. Click **"🚗"** button to open route planner
3. Click **"📍 Use My Current Location"**
4. Click **"Calculate Route"**
5. Map **automatically tilts to 3D** for better route visualization
6. Route summary panel displays distance/duration

### **Compare Property Locations**
1. Enable **"🏙️ 3D View"** in top bar
2. Zoom in to street level
3. See buildings in context
4. Use **"🔄 Reset View"** between comparisons
5. Toggle **"🚦 Traffic Layer"** for accessibility

---

## 🛠️ Configuration

Edit `config.js`:
```javascript
const CONFIG = {
    GOOGLE_MAPS_API_KEY: 'YOUR_API_KEY_HERE',
    DEFAULT_CENTER: { lat: 12.9716, lng: 77.5946 },
    DEFAULT_ZOOM: 12
};
```

**Required Google Maps APIs:**
- Maps JavaScript API (with Map ID for 3D)
- Places API
- Directions API
- Geometry API

---

## 💡 Tips & Best Practices

- **3D buildings:** Zoom to level 16+ for best 3D building visibility
- **Route visualization:** Routes automatically trigger 3D view for better perspective
- **Quick nearby search:** Use "📍 Nearby" button on property cards
- **Compare properties:** Use "🔄 Reset View" between comparisons
- **Check traffic:** Enable traffic layer before planning client visits
- **Rotate 3D view:** Hold Shift + drag to rotate tilted map

---

## 🐛 Troubleshooting

**Map not loading?**
- Check API key in `config.js`
- Verify all required APIs are enabled in Google Cloud Console

**3D buildings not showing?**
- Zoom in closer (level 16-18)
- Ensure using http://localhost (not file://)
- Check that Map ID is configured correctly

**Nearby search not working?**
- Ensure Places API is enabled
- Check API quotas in Google Cloud Console

**Route fails?**
- Verify Directions API is enabled
- Check network connection

**Location not working?**
- Browser needs permission (click Allow)
- HTTPS/localhost required for geolocation

---

## 📚 Documentation

Additional documentation in `/docs/`:
- `PROJECT_STATUS.md` - Current feature status
- `PROPERTY_TO_NEARBY_ROUTE.md` - Route planning details
- `USAGE_GUIDE.md` - Detailed usage instructions

---

## 🔄 Recent Updates (v1.3)

- ✅ Moved map controls to top category bar
- ✅ Added 3D view toggle with Google Maps 3D buildings
- ✅ Auto-enable 3D view when calculating routes
- ✅ Removed custom building footprint overlay (using Google's native 3D)
- ✅ Improved route visualization with perspective view
- ✅ Cleaner map interface (no floating controls)

---

**Version:** 1.3
**Status:** ✅ Production Ready
**Main File:** `index.html`
**Server:** Recommended via `python3 -m http.server 8000`
