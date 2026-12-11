import React from "react";
import { Link } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";
import { useProfile } from "@/hooks/useProfile";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Apple, Dumbbell, Utensils, BarChart3, Settings, Activity, User, Brain, Calendar, AlertCircle } from "lucide-react";

const navigationItems = [
  { title: "Meal Planner", icon: <Utensils className="h-5 w-5" />, href: "/meals" },
  { title: "Activity Tracker", icon: <Activity className="h-5 w-5" />, href: "/tracker" },
  { title: "Progress", icon: <BarChart3 className="h-5 w-5" />, href: "/progress" },
  { title: "AI Assistant", icon: <Brain className="h-5 w-5" />, href: "/assistant" },
  { title: "Settings", icon: <Settings className="h-5 w-5" />, href: "/settings" },
];

export default function DashboardPage() {
  const { user } = useAuth();
  const { profile, loading: profileLoading, error: profileError, fetchProfile, createProfile } = useProfile();
  const today = new Date().toLocaleDateString("en-US", {
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric",
  });

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b bg-card">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center space-x-2">
            <div className="bg-primary text-primary-foreground rounded-full p-2">
              <Brain className="h-5 w-5" />
            </div>
            <h1 className="text-2xl font-bold">NUTRINEST AI</h1>
          </div>
          <div className="flex items-center space-x-4">
            <span className="text-sm text-muted-foreground">{user?.full_name || user?.email}</span>
            <Button variant="ghost" asChild>
              <Link to="/settings">Settings</Link>
            </Button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8">
        <div className="space-y-8">
          {/* Welcome Section */}
          <div className="space-y-2">
            <h1 className="text-3xl font-bold">Good morning, {user?.full_name?.split(" ")[0] || "there"}!</h1>
            <p className="text-muted-foreground">
              {today}
            </p>
          </div>

          {/* Quick Stats - Connected to backend profile */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Today's Calories</CardTitle>
                <Apple className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {profile?.bmi ? "Profile loaded" : "—"}
                </div>
                <p className="text-xs text-muted-foreground">
                  {profile ? `Height: ${profile.height_cm}cm, Weight: ${profile.weight_kg}kg` : "Generate a meal plan to track"}
                </p>
                <Button className="mt-2 w-full text-xs" asChild>
                  <Link to="/meals">Generate Meal Plan</Link>
                </Button>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Profile Status</CardTitle>
                <Dumbbell className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {profile ? "Complete" : "—"}
                </div>
                <p className="text-xs text-muted-foreground">
                  {profile ? `Activity: ${profile.activity_level}` : "Complete your profile to track"}
                </p>
                <Button className="mt-2 w-full text-xs" asChild>
                  <Link to="/settings">View Profile</Link>
                </Button>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Dietary Preference</CardTitle>
                <Activity className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {profile?.dietary_preference || "—"}
                </div>
                <p className="text-xs text-muted-foreground">
                  {profile ? `Meals: ${profile.meal_frequency} per day` : "Set preferences in settings"}
                </p>
              </CardContent>
            </Card>
          </div>

          {/* Profile Error State */}
          {profileError && (
            <Card className="border-destructive bg-destructive/5">
              <CardContent className="flex items-center space-x-3 p-4">
                <AlertCircle className="h-5 w-5 text-destructive" />
                <div>
                  <p className="font-medium text-destructive">Profile Error</p>
                  <p className="text-sm text-muted-foreground">{profileError}</p>
                </div>
                <Button variant="outline" size="sm" onClick={() => fetchProfile()}>
                  Retry
                </Button>
              </CardContent>
            </Card>
          )}

          {/* Profile Loading State */}
          {profileLoading && !profile && (
            <Card>
              <CardContent className="text-center py-8">
                <div className="flex items-center justify-center space-x-2">
                  <div className="animate-spin rounded-full h-6 w-6 border-2 border-primary border-t-transparent"></div>
                  <span className="text-muted-foreground">Loading profile...</span>
                </div>
              </CardContent>
            </Card>
          )}

          {/* Navigation Grid */}
          <div>
            <h2 className="text-2xl font-bold mb-4">Quick Links</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {navigationItems.map((item) => (
                <Card key={item.title}>
                  <CardHeader>
                    <CardTitle className="flex items-center space-x-3">
                      {item.icon}
                      <span>{item.title}</span>
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <Button asChild>
                      <Link to={item.href}>Open {item.title}</Link>
                    </Button>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>

          {/* Today's Meals */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <Calendar className="h-5 w-5" />
                <span>Today's Meal Plan</span>
              </CardTitle>
              <CardDescription>
                Your personalized nutrition plan for {today}
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="text-center py-8 text-muted-foreground">
                <p>No meal plan generated for today.</p>
                <Button className="mt-4" asChild>
                  <Link to="/meals">Generate Meal Plan</Link>
                </Button>
              </div>
            </CardContent>
          </Card>

          {/* Quick Actions */}
          <Card>
            <CardHeader>
              <CardTitle>Quick Actions</CardTitle>
              <CardDescription>
                Common tasks to manage your nutrition
              </CardDescription>
            </CardHeader>
            <CardContent className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              <Button asChild variant="outline" className="h-auto p-4 flex flex-col items-start">
                <Link to="/meals">
                  <Utensils className="h-6 w-6 mb-2" />
                  <span className="font-medium">Generate Meal Plan</span>
                  <span className="text-xs text-muted-foreground">Create today's nutrition plan</span>
                </Link>
              </Button>
              <Button asChild variant="outline" className="h-auto p-4 flex flex-col items-start">
                <Link to="/tracker">
                  <Activity className="h-6 w-6 mb-2" />
                  <span className="font-medium">Log Activity</span>
                  <span className="text-xs text-muted-foreground">Record exercise or movement</span>
                </Link>
              </Button>
              <Button asChild variant="outline" className="h-auto p-4 flex flex-col items-start">
                <Link to="/assistant">
                  <Brain className="h-6 w-6 mb-2" />
                  <span className="font-medium">Ask AI Assistant</span>
                  <span className="text-xs text-muted-foreground">Nutrition questions & guidance</span>
                </Link>
              </Button>
            </CardContent>
          </Card>
        </div>
      </main>
    </div>
  );
}