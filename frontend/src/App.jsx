import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import About from "./pages/About.jsx";
import AnimalDetail from "./pages/AnimalDetail.jsx";
import AnimalRegistration from "./pages/AnimalRegistration.jsx";
import AuthPage from "./pages/AuthPage.jsx";
import BreedClassification from "./pages/BreedClassification.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import GisMap from "./pages/GisMap.jsx";
import OwnerDashboard from "./pages/OwnerDashboard.jsx";
import Records from "./pages/Records.jsx";
import SubsidyRecommendations from "./pages/SubsidyRecommendations.jsx";

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<AuthPage />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<Layout />}>
          <Route path="/" element={<Dashboard />} />
          <Route path="/animals/new" element={<AnimalRegistration />} />
          <Route path="/animals/:animalId" element={<AnimalDetail />} />
          <Route path="/records" element={<Records />} />
          <Route path="/vaccination" element={<Records />} />
          <Route path="/breeding" element={<Records />} />
          <Route path="/health-records" element={<Records />} />
          <Route path="/map" element={<GisMap />} />
          <Route path="/subsidy-recommendations" element={<SubsidyRecommendations />} />
          <Route path="/owner-dashboard" element={<OwnerDashboard />} />
          <Route path="/breed-classification" element={<BreedClassification />} />
          <Route path="/about" element={<About />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
