import React from "react";
import { Link } from "@react-router/dom";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Check, Apple, Dumbbell, Brain, Heart, Shield, Target, Users } from "lucide-react";

const features = [
  {
    icon: <Apple className="h-6 w-6 text-primary" />,
    title: "Personalized Meal Plans",
    description: "AI-generated nutrition plans tailored to your health profile, preferences, and goals.",
  },
  {
    icon: <Dumbbell className="h-6 w-6 text-primary" />,
    title: "Exercise Recommendations",
    description: "Safe, personalized physical activity suggestions based on your health conditions.",
  },
  {
    icon: <Brain className="h-6 w-6 text-primary" />,
    title: "AI Nutrition Assistant",
    description: "Ask questions about nutrition, get food alternatives, and understand your recommendations.",
  },
  {
    icon: <Shield className="h-6 w-6 text-primary" />,
    title: "Clinically-Supported Safety",
    description: "All recommendations follow clinician-reviewed guidelines with safety checks.",
  },
  {
    icon: <Target className="h-6 w-6 text-primary" />,
    title: "Progress Tracking",
    description: "Monitor your meal adherence, nutrient intake, and activity levels.",
  },
  {
    icon: <Heart className="h-6 w-6 text-primary" />,
    title: "Health Condition Support",
    description: "Works with your diagnosed conditions while respecting medical restrictions.",
  },
];

const benefits = [
  "Evidence-based nutrition recommendations",
  "Food data traceable to USDA and other sources",
  "Safety-first approach with clinical oversight",
  "Respects allergies, intolerances, and dietary restrictions",
  "Indian food preferences supported",
  "HIPAA-aligned data privacy",
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b bg-card">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center space-x-2">
            <div className="bg-primary text-primary-foreground rounded-full p-2">
              <Brain className="h-5 w-5" />
            </div>
            <h1 className="text-2xl font-bold text-foreground">NUTRINEST AI</h1>
          </div>
          <nav className="hidden md:flex items-center space-x-6">
            <a href="#features" className="text-sm font-medium hover:text-primary transition-colors">Features</a>
            <a href="#benefits" className="text-sm font-medium hover:text-primary transition-colors">Benefits</a>
            <a href="#health" className="text-sm font-medium hover:text-primary transition-colors">Health Disclaimer</a>
          </nav>
          <div className="flex items-center space-x-4">
            <Button variant="ghost" asChild>
              <Link to="/login">Sign In</Link>
            </Button>
            <Button asChild>
              <Link to="/register">Get Started</Link>
            </Button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-20 lg:py-32 bg-gradient-to-b from-background to-muted/30">
        <div className="container mx-auto px-4 text-center">
          <h2 className="text-4xl md:text-5xl lg:text-6xl font-bold tracking-tight mb-6">
            <span className="text-foreground">Personalized Nutrition </span>
            <span className="text-primary">Powered by AI</span>
          </h2>
          <p className="text-xl text-muted-foreground max-w-3xl mx-auto mb-8">
            NUTRINEST AI helps you understand and manage your nutrition through personalized food recommendations
            based on your health profile, conditions, and preferences — not just generic advice.
          </p>
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 mb-12">
            <Button size="lg" asChild>
              <Link to="/register">Start Your Journey</Link>
            </Button>
            <Button variant="outline" size="lg" asChild>
              <a href="#features">Watch Demo</a>
            </Button>
          </div>
          <div className="max-w-3xl mx-auto">
            <p className="text-sm text-muted-foreground text-center">
              Start with free tier. AI-powered nutrition made safe and accessible.
            </p>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 bg-background">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold mb-4">How It Works</h2>
            <p className="text-muted-foreground max-w-2xl mx-auto">
              A simple, safe process to get personalized nutrition recommendations
            </p>
          </div>

          <div className="grid md:grid-cols-4 gap-8">
            <div className="text-center">
              <div className="bg-primary text-primary-foreground rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4 font-bold">
                1
              </div>
              <h3 className="font-semibold mb-2">Create Profile</h3>
              <p className="text-muted-foreground text-sm">
                Share your age, height, weight, activity level, and dietary preferences.
              </p>
            </div>

            <div className="text-center">
              <div className="bg-primary text-primary-foreground rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4 font-bold">
                2
              </div>
              <h3 className="font-semibold mb-2">Health Assessment</h3>
              <p className="text-muted-foreground text-sm">
                Add health conditions, allergies, and medical restrictions safely.
              </p>
            </div>

            <div className="text-center">
              <div className="bg-primary text-primary-foreground rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4 font-bold">
                3
              </div>
              <h3 className="font-semibold mb-2">Get AI Recommendations</h3>
              <p className="text-muted-foreground text-sm">
                Receive personalized meal plans with safety checks.
              </p>
            </div>

            <div className="text-center">
              <div className="bg-primary text-primary-foreground rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4 font-bold">
                4
              </div>
              <h3 className="font-semibold mb-2">Track Progress</h3>
              <p className="text-muted-foreground text-sm">
                Monitor your meals, activities, and nutrient intake.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-20 bg-muted/20">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold mb-4">Powerful Features</h2>
            <p className="text-muted-foreground max-w-2xl mx-auto">
              Everything you need for personalized nutrition management
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, index) => (
              <Card key={index}>
                <CardHeader>
                  <CardTitle className="flex items-center space-x-3">
                    {feature.icon}
                    <span>{feature.title}</span>
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <CardDescription>{feature.description}</CardDescription>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Benefits */}
      <section id="benefits" className="py-20 bg-background">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold mb-4">Why Choose NUTRINEST AI</h2>
            <p className="text-muted-foreground max-w-2xl mx-auto">
              Built with safety, accuracy, and user privacy at the core
            </p>
          </div>

          <div className="max-w-4xl mx-auto">
            <ul className="space-y-4">
              {benefits.map((benefit, index) => (
                <li key={index} className="flex items-start space-x-3">
                  <Check className="h-5 w-5 text-primary flex-shrink-0 mt-0.5" />
                  <span className="text-lg">{benefit}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      {/* Clinical Disclaimer */}
      <section id="health" className="py-20 bg-card">
        <div className="container mx-auto px-4 max-w-3xl">
          <Card className="border-destructive">
            <CardHeader>
              <CardTitle className="text-destructive">Important Healthcare Disclaimer</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-muted-foreground mb-4">
                NUTRINEST AI is a nutrition education and health-support platform, not a medical device.
                The information provided is for educational purposes only and should not be considered
                medical advice, diagnosis, or treatment.
              </p>
              <p className="text-muted-foreground mb-4">
                <strong>Always consult with a qualified healthcare professional</strong> before making
                any changes to your diet, exercise routine, or medication regimen. If you have:
              </p>
              <ul className="list-disc list-inside text-muted-foreground mb-4 space-y-1">
                <li>Kidney disease, liver disease, or other chronic conditions</li>
                <li>Diabetes requiring medication management</li>
                <li>Pregnancy or breastfeeding</li>
                <li>Severe allergies or history of anaphylaxis</li>
                <li>Eating disorders or disordered eating patterns</li>
                <li>Any other medical condition requiring dietary management</li>
              </ul>
              <p className="text-muted-foreground text-sm">
                NUTRINEST AI provides general nutrition guidance. For personalized medical nutrition
                therapy, please work with a registered dietitian or your healthcare provider.
              </p>
            </CardContent>
          </Card>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-foreground text-background py-12">
        <div className="container mx-auto px-4">
          <div className="grid md:grid-cols-4 gap-8 mb-12">
            <div>
              <h3 className="font-bold text-lg mb-4">NUTRINEST AI</h3>
              <p className="text-sm text-background/80">
                AI-powered personalized nutrition and fitness platform.
              </p>
            </div>
            <div>
              <h4 className="font-semibold mb-3">Product</h4>
              <ul className="space-y-2">
                <li><a href="#" className="text-sm hover:underline">Features</a></li>
                <li><a href="#" className="text-sm hover:underline">Pricing</a></li>
                <li><a href="#" className="text-sm hover:underline">API</a></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-3">Company</h4>
              <ul className="space-y-2">
                <li><a href="#" className="text-sm hover:underline">About</a></li>
                <li><a href="#" className="text-sm hover:underline">Careers</a></li>
                <li><a href="#" className="text-sm hover:underline">Contact</a></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-3">Legal</h4>
              <ul className="space-y-2">
                <li><a href="#" className="text-sm hover:underline">Privacy Policy</a></li>
                <li><a href="#" className="text-sm hover:underline">Terms of Service</a></li>
                <li><a href="#" className="text-sm hover:underline">Disclaimer</a></li>
              </ul>
            </div>
          </div>

          <div className="border-t border-background/20 pt-8 text-center">
            <p className="text-sm text-background/80">
              &copy; {new Date().getFullYear()} NUTRINEST AI. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}