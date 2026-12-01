# StudentDB
### Mobile Student Database Management System

**Version:** 1.0.0  
**Platform:** Android  
**Project Type:** Mobile-Oriented Student Database Management System  
**Backend Hosting:** Railway

---

## 1. Project Overview

StudentDB is a mobile-oriented Student Database Management System designed to simplify student information management through an Android application.

The system provides a centralized platform where authorized administrators can manage student records, programmes and academic information, while students can access the system through their accounts.

StudentDB uses an Android WebView application connected to a remotely hosted Flask backend.

## 2. Project Objectives

The main objectives of StudentDB are:

- To simplify student information management.
- To provide secure student and administrator authentication.
- To provide centralized access to student records.
- To support mobile access to student information.
- To improve accessibility and efficiency in database management.

## 3. Main Features

### Student Features
- Student login.
- Student dashboard.
- Access to available student information.
- Mobile-friendly navigation.

### Administrator Features
- Administrator authentication.
- Admin dashboard.
- Student record management.
- Programme management.
- Student database overview.
- Administrative navigation.

### System Features
- Android application support.
- WebView integration.
- Remote backend communication.
- Persistent database storage.
- Responsive user interface.
- Centralized database management.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Backend | Python |
| Backend Framework | Flask |
| Database | ZODB |
| Frontend | HTML5 |
| Styling | CSS3 |
| Client-side functionality | JavaScript |
| Android Application | Android WebView |
| Android Development | Android Studio |
| Programming Language | Java |
| Hosting | Railway |
| Version Control | Git and GitHub |

## 5. System Architecture

StudentDB uses a client-server architecture.

The Android application communicates with the remotely hosted Flask backend through HTTPS.

```text
       ANDROID DEVICE
             |
             |
       StudentDB App
             |
             |
         WebView
             |
             |
       HTTPS Connection
             |
             |
      RAILWAY PLATFORM
             |
             |
        Flask Backend
             |
             |
        ZODB Database
             |
             |
      Student Information
```

## 6. Android Application

The Android application provides a mobile interface for accessing StudentDB.

Main Android components include:

- MainActivity.java
- activity_main.xml
- AndroidManifest.xml
- Android application resources.
- Launcher application icon.

The application connects to the hosted StudentDB backend using HTTPS.

## 7. Database Management

StudentDB uses ZODB as its database storage technology.

Persistent database storage is configured using a Railway Volume.

This allows database information to remain available after supported application restarts and deployments.

## 8. Deployment

The backend is hosted on Railway.

Production backend:

https://my-mobile-database-secretkey.up.railway.app

The Android application communicates with this backend through its WebView interface.

## 9. Installation

### Android Installation

1. Obtain the official StudentDB release APK.
2. Transfer the APK to an Android device.
3. Open the APK using the device file manager.
4. Approve installation if Android requests permission.
5. Complete installation.
6. Open StudentDB.
7. Connect to the internet.
8. Access the login page.

### Administrator Access

Administrators must use their authorized administrator credentials.

### Student Access

Students must use their authorized student accounts.

## 10. Testing and Verification

StudentDB has successfully passed the following practical tests:

| Test | Result |
|---|---|
| Debug APK generation | Successful |
| Release APK generation | Successful |
| APK signing validation | Successful |
| Installation on first Android device | Successful |
| Installation on second Android device | Successful |
| Student authentication | Successful |
| Administrator authentication | Successful |
| Student dashboard | Successful |
| Administrator dashboard | Successful |
| Navigation | Successful |
| Railway backend communication | Successful |
| Database persistence verification | Successful |

## 11. Security Considerations

StudentDB uses HTTPS for communication between the Android application and the hosted backend.

Important security recommendations:

- Keep administrator credentials confidential.
- Never publish passwords or secret environment variables.
- Keep the Android release signing key secure.
- Maintain a backup of the signing key.
- Restrict access to administrative functions.
- Maintain regular database backups.

## 12. Project Version

**Product Name:** StudentDB  
**Version:** 1.0.0  
**Release Type:** Initial Production Release  
**Platform:** Android  
**Status:** Successfully tested on two Android devices.

## 13. Future Improvements

Potential future development includes:

- Advanced student search and filtering.
- Student profile management.
- Student academic reports.
- Database export and import.
- Improved administrative analytics.
- Additional access-control features.
- Automated database backup management.
- Enhanced mobile notifications.

## 14. Conclusion

StudentDB provides a mobile-oriented approach to student database management.

The successful integration of the Android WebView application, Flask backend and persistent ZODB storage establishes the foundation for a centralized student information management platform.

The initial release has been successfully built, signed, installed and tested on two Android devices.

---

**StudentDB – Mobile Student Database Management System**

*Manage. Access. Organize.*