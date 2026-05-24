import { NavigationContainer } from "@react-navigation/native";
import { createNativeStackNavigator } from "@react-navigation/native-stack";

import { TabNavigator } from "./TabNavigator";
import { ConversationDetailScreen } from "../screens/ConversationDetailScreen";
import type { RootStackParamList } from "./types";

const Stack = createNativeStackNavigator<RootStackParamList>();

export function RootNavigator() {
    return (
        <NavigationContainer>
            <Stack.Navigator
                screenOptions={{
                    headerShadowVisible: false,
                    headerStyle: { backgroundColor: "#F8FAFC" },
                    headerTitleStyle: { fontWeight: "600" },
                    headerTintColor: "#0F172A",
                }}
            >
                <Stack.Screen
                    name="Tabs"
                    component={TabNavigator}
                    options={{ headerShown: false }}
                />
                <Stack.Screen
                    name="ConversationDetail"
                    component={ConversationDetailScreen}
                    options={{ title: "Conversation", headerBackTitle: "Back" }}
                />
            </Stack.Navigator>
        </NavigationContainer>
    );
}