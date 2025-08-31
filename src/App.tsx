import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { Layout } from "./components/layout/Layout";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { queryClient } from "@/services/httpClient";
import { useAutoLogin } from "@/hooks/useAutoLogin";
import Index from "./pages/Index";
import Agences from "./pages/Agences";
import Bailleurs from "./pages/Bailleurs";
import Biens from "./pages/Biens";
import Locataires from "./pages/Locataires";
import Contrats from "./pages/Contrats";
import Paiements from "./pages/Paiements";
import Depenses from "./pages/Depenses";
import Reversements from "./pages/Reversements";
import Parametres from "./pages/Parametres";
import Login from "./pages/Login";
import NotFound from "./pages/NotFound";

const App = () => {
  useAutoLogin();

  return (
    <QueryClientProvider client={queryClient}>
      <TooltipProvider>
        <Toaster />
        <Sonner />
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/" element={
              <ProtectedRoute>
                <Layout>
                  <Index />
                </Layout>
              </ProtectedRoute>
            } />
            <Route path="/agences" element={
              <ProtectedRoute>
                <Layout>
                  <Agences />
                </Layout>
              </ProtectedRoute>
            } />
            <Route path="/bailleurs" element={
              <ProtectedRoute>
                <Layout>
                  <Bailleurs />
                </Layout>
              </ProtectedRoute>
            } />
            <Route path="/biens" element={
              <ProtectedRoute>
                <Layout>
                  <Biens />
                </Layout>
              </ProtectedRoute>
            } />
            <Route path="/locataires" element={
              <ProtectedRoute>
                <Layout>
                  <Locataires />
                </Layout>
              </ProtectedRoute>
            } />
            <Route path="/contrats" element={
              <ProtectedRoute>
                <Layout>
                  <Contrats />
                </Layout>
              </ProtectedRoute>
            } />
            <Route path="/paiements" element={
              <ProtectedRoute>
                <Layout>
                  <Paiements />
                </Layout>
              </ProtectedRoute>
            } />
            <Route path="/depenses" element={
              <ProtectedRoute>
                <Layout>
                  <Depenses />
                </Layout>
              </ProtectedRoute>
            } />
            <Route path="/reversements" element={
              <ProtectedRoute>
                <Layout>
                  <Reversements />
                </Layout>
              </ProtectedRoute>
            } />
            <Route path="/parametres" element={
              <ProtectedRoute>
                <Layout>
                  <Parametres />
                </Layout>
              </ProtectedRoute>
            } />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </BrowserRouter>
      </TooltipProvider>
    </QueryClientProvider>
  );
};

export default App;
