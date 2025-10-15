# Smart Event Management System - Node.js Version

A modern, high-performance database-driven application for automating university-level event management, built with Node.js, Express.js, and MySQL.

## 🚀 Features

- **Event Management**: Create, schedule, and manage university events
- **Student Registration**: Real-time registration system with capacity management
- **AI Recommendations**: Machine learning-based time optimization
- **Analytics Dashboard**: Comprehensive event analytics and reporting
- **Notification System**: Email and SMS notifications
- **Role-based Access**: Student, organizer, and admin interfaces
- **Database Integration**: MySQL with connection pooling and fallback to sample data

## 🛠️ Technology Stack

- **Backend**: Node.js, Express.js
- **Database**: MySQL with mysql2 driver
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Security**: Helmet.js, CORS, Rate Limiting
- **Performance**: Compression, Connection Pooling
- **Development**: Nodemon for hot reloading

## 📦 Installation

### Prerequisites
- Node.js (v18.0.0 or higher)
- MySQL (optional - app works with sample data)
- npm or yarn

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/Ayush88998/dbms-project.git
   cd dbms-project
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Environment Configuration** (Optional)
   ```bash
   cp .env.example .env
   # Edit .env with your database credentials
   ```

4. **Start the application**
   ```bash
   # Development mode with hot reloading
   npm run dev
   
   # Production mode
   npm start
   ```

## 🌐 Access Points

- **Student Portal**: http://localhost:3000
- **Admin Dashboard**: http://localhost:3000/admin.html
- **API Documentation**: http://localhost:3000/api/events

## 📊 API Endpoints

### Events
- `GET /api/events` - Get all events
- `GET /api/events/:id` - Get specific event
- `POST /api/events` - Create new event

### Students
- `GET /api/students` - Get all students
- `GET /api/students/:id` - Get specific student

### Registrations
- `GET /api/registrations` - Get all registrations
- `POST /api/registrations` - Register for event

### Analytics
- `GET /api/analytics/events` - Get event analytics

### AI Features
- `POST /api/ai/recommendations` - Get AI recommendations
- `GET /api/ai/model-status` - Check AI model status

## 🗄️ Database Schema

The application supports MySQL database integration with the following tables:
- `Students` - Student information
- `Events` - Event details
- `Venues` - Venue information
- `Registrations` - Event registrations
- `Notifications` - System notifications
- `Attendance` - Event attendance tracking

## 🔧 Configuration

### Environment Variables
```env
# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=smart_event_management

# Server Configuration
PORT=3000
NODE_ENV=development
FRONTEND_URL=http://localhost:3000

# Email Configuration
MAIL_HOST=smtp.gmail.com
MAIL_PORT=587
MAIL_USER=your-email@gmail.com
MAIL_PASS=your-app-password

# JWT Secret
JWT_SECRET=your-super-secret-jwt-key
```

## 🚀 Deployment

### Production Setup

1. **Install PM2** (Process Manager)
   ```bash
   npm install -g pm2
   ```

2. **Start with PM2**
   ```bash
   pm2 start server.js --name "event-management"
   pm2 save
   pm2 startup
   ```

3. **Nginx Configuration** (Optional)
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://localhost:3000;
           proxy_http_version 1.1;
           proxy_set_header Upgrade $http_upgrade;
           proxy_set_header Connection 'upgrade';
           proxy_set_header Host $host;
           proxy_cache_bypass $http_upgrade;
       }
   }
   ```

## 📈 Performance Features

- **Connection Pooling**: Efficient database connection management
- **Compression**: Gzip compression for faster responses
- **Rate Limiting**: API rate limiting to prevent abuse
- **Security Headers**: Helmet.js for security
- **Caching**: Built-in response caching
- **Error Handling**: Comprehensive error handling and logging

## 🧪 Testing

```bash
# Run tests
npm test

# Run with coverage
npm run test:coverage
```

## 📝 Scripts

- `npm start` - Start production server
- `npm run dev` - Start development server with nodemon
- `npm test` - Run test suite
- `npm run build` - Build for production

## 🔒 Security Features

- **Helmet.js**: Security headers
- **CORS**: Cross-origin resource sharing
- **Rate Limiting**: API rate limiting
- **Input Validation**: Request validation
- **SQL Injection Protection**: Parameterized queries

## 📊 Monitoring

The application includes built-in monitoring for:
- Database connection status
- API response times
- Error rates
- Memory usage

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 👥 Team

- **Ayush Rana** - Lead Developer
- **Pinderpal Singh** - Backend Developer
- **Atharv Mishra** - Frontend Developer
- **Siddarth Rawat** - Database Developer

## 🆚 Node.js vs Python Comparison

| Feature | Node.js Version | Python Version |
|---------|------------------|----------------|
| Performance | ⚡ High (Async I/O) | 🐌 Medium |
| Scalability | 📈 Excellent | 📊 Good |
| Development Speed | 🚀 Fast | 🐢 Moderate |
| Memory Usage | 💾 Low | 💾 High |
| Ecosystem | 📦 Huge | 📦 Large |
| Learning Curve | 📚 Moderate | 📚 Easy |

## 🎯 Next Steps

1. **Database Integration**: Connect to MySQL database
2. **Authentication**: Implement JWT authentication
3. **Real-time Features**: Add WebSocket support
4. **Mobile App**: Create React Native mobile app
5. **AI Integration**: Connect to ML services
6. **Deployment**: Deploy to cloud platforms

---

**Built with ❤️ by the Smart Event Management Team**
