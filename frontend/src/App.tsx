import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { ProtectedRoute } from './components/ProtectedRoute';
import { AuthProvider } from './context/AuthContext';
import { AnalyticsPage } from './pages/AnalyticsPage';
import { CandidateComparisonPage } from './pages/CandidateComparisonPage';
import { CandidateProfilePage } from './pages/CandidateProfilePage';
import { CandidateRankingPage } from './pages/CandidateRankingPage';
import { CreateJobPage } from './pages/CreateJobPage';
import { DashboardPage } from './pages/DashboardPage';
import { JobDetailsPage } from './pages/JobDetailsPage';
import { JobsListPage } from './pages/JobsListPage';
import { LandingPage } from './pages/LandingPage';
import { LoginPage } from './pages/LoginPage';
import { NotificationsPage } from './pages/NotificationsPage';
import { ProcessingDashboardPage } from './pages/ProcessingDashboardPage';
import { RegisterPage } from './pages/RegisterPage';
import { ReportsPage } from './pages/ReportsPage';
import { ResumeUploadPage } from './pages/ResumeUploadPage';
import { ScreeningResultsPage } from './pages/ScreeningResultsPage';
import { SettingsPage } from './pages/SettingsPage';
import { ShortlistedPage } from './pages/ShortlistedPage';

export function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          <Route path="/dashboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
          <Route path="/jobs" element={<ProtectedRoute><JobsListPage /></ProtectedRoute>} />
          <Route path="/jobs/create" element={<ProtectedRoute><CreateJobPage /></ProtectedRoute>} />
          <Route path="/jobs/:id" element={<ProtectedRoute><JobDetailsPage /></ProtectedRoute>} />
          <Route path="/screen" element={<ProtectedRoute><ResumeUploadPage /></ProtectedRoute>} />
          <Route path="/processing" element={<ProtectedRoute><ProcessingDashboardPage /></ProtectedRoute>} />
          <Route path="/results" element={<ProtectedRoute><ScreeningResultsPage /></ProtectedRoute>} />
          <Route path="/rankings" element={<ProtectedRoute><CandidateRankingPage /></ProtectedRoute>} />
          <Route path="/candidates/:id" element={<ProtectedRoute><CandidateProfilePage /></ProtectedRoute>} />
          <Route path="/compare" element={<ProtectedRoute><CandidateComparisonPage /></ProtectedRoute>} />
          <Route path="/shortlisted" element={<ProtectedRoute><ShortlistedPage /></ProtectedRoute>} />
          <Route path="/analytics" element={<ProtectedRoute><AnalyticsPage /></ProtectedRoute>} />
          <Route path="/reports" element={<ProtectedRoute><ReportsPage /></ProtectedRoute>} />
          <Route path="/notifications" element={<ProtectedRoute><NotificationsPage /></ProtectedRoute>} />
          <Route path="/settings" element={<ProtectedRoute><SettingsPage /></ProtectedRoute>} />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
