import React from "react";
import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Apple, Dumbbell, Utensils, BarChart3, Settings, Activity, User, Brain } from "lucide-react";

const navigationItems = [
  { title: "Today's Meals", icon: <Utensils className="h-5 w-5" />, href: "/meals" },
  { title: "Diet Planner", icon: <Apple className="h-5 w-5" />, href: "/diet-planner" },
  { title: "Activity Tracker", icon: <Activity className="h-5 w-5" />, href: "/tracker" },
  { title: "Progress Analytics", icon: <BarChart3 className="h-5 w-5" />, href: "/analytics" },
  { title: "Settings", icon: <Settings className="h-5 w-5" />, href: "/settings" },
  { title: "Profile", icon: <User className="h-5 w-5" />, href: "/profile" },
];

export default function DashboardPage() {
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
          <Button variant="ghost" asChild>
            <Link to="/settings">Settings</Link>
          </Button>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-8">
        <div className="space-y-8">
          {/* Welcome Section */}
          <div className="space-y-2">
            <h1 className="text-3xl font-bold">Good morning, User!</h1>
            <p className="text-muted-foreground">
              Your personalized nutrition dashboard is ready.
            </p>
          </div>

          {/* Quick Stats */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Today's Calories</CardTitle>
                <Apple className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">0 / 2000</div>
                <p className="text-xs text-muted-foreground">Not logged yet today</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Protein</CardTitle>
                <Dumbbell className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">0 / 100g</div>
                <p className="text-xs text-muted-foreground">0% of daily target</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">Water Intake</CardTitle>
                <Activity className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">0 / 8 glasses</div>
                <p className="text-xs text-muted-foreground">Get started to track</p>
              </CardContent>
            </Card>
          </div>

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
                      <Link to={item.href}>Go to {item.title}</Link>
                    </Button>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>

          {/* Today's Meals Placeholder */}
          <Card>
            <CardHeader>
              <CardTitle>Today's Meal Plan</CardTitle>
              <CardDescription>
                Your personalized plan for December 10, 2024
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="text-center py-8 text-muted-foreground">
                <p>Your meal plan will appear here after profile completion.</p>
                <Button className="mt-4" asChild>
                  <Link to="/onboarding">Complete Your Profile</Link>
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </main>
    </div>
  );
}