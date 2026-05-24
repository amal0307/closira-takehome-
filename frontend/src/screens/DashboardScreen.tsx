import { ScrollView, Text, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { useNavigation } from "@react-navigation/native";
import type { NativeStackNavigationProp } from "@react-navigation/native-stack";

import { Card } from "../components/Card";
import { StatCard } from "../components/StatCard";
import { QuickActionButton } from "../components/QuickActionButton";
import { ActivityFeedRow } from "../components/ActivityFeedRow";
import { EmptyState } from "../components/EmptyState";
import { ScreenHeader } from "../components/ScreenHeader";
import { getDashboardStats, getRecentActivity } from "../utils/data";
import type { RootStackParamList } from "../navigation/types";

export function DashboardScreen() {
    const navigation =
        useNavigation<NativeStackNavigationProp<RootStackParamList>>();

    const stats = getDashboardStats();
    const activity = getRecentActivity();

    const today = new Date().toLocaleDateString(undefined, {
        weekday: "long",
        month: "short",
        day: "numeric",
    });

    return (
        <SafeAreaView className="flex-1 bg-ink-50" edges={["top"]}>
            <ScrollView
                showsVerticalScrollIndicator={false}
                contentContainerStyle={{ paddingBottom: 24 }}
            >
                <ScreenHeader title="Good morning" subtitle={today} />

                <View className="px-5 gap-3">
                    <View className="flex-row gap-3">
                        <StatCard
                            label="Leads today"
                            value={stats.leads_today}
                            icon="people-outline"
                            accent="brand"
                        />
                        <StatCard
                            label="Missed enquiries"
                            value={stats.missed_enquiries}
                            icon="alert-circle-outline"
                            accent="warning"
                        />
                    </View>
                    <View className="flex-row gap-3">
                        <StatCard
                            label="Open escalations"
                            value={stats.open_escalations}
                            icon="flag-outline"
                            accent="danger"
                        />
                        <StatCard
                            label="Follow-ups due"
                            value={stats.follow_ups_due}
                            icon="time-outline"
                            accent="success"
                        />
                    </View>
                </View>

                <View className="px-5 mt-6">
                    <Text className="text-sm font-semibold text-ink-700 mb-3 uppercase tracking-wide">
                        Quick actions
                    </Text>
                    <View className="flex-row gap-3">
                        <QuickActionButton
                            label="New lead"
                            icon="add-circle-outline"
                        />
                        <QuickActionButton
                            label="View escalations"
                            icon="flag-outline"
                        />
                        <QuickActionButton
                            label="Review follow-ups"
                            icon="time-outline"
                        />
                    </View>
                </View>

                <View className="px-5 mt-6">
                    <Text className="text-sm font-semibold text-ink-700 mb-2 uppercase tracking-wide">
                        Recent activity
                    </Text>
                    <Card className="py-0 px-4">
                        {activity.length === 0 ? (
                            <EmptyState
                                title="No recent activity"
                                description="When customers reach out, you'll see them here."
                            />
                        ) : (
                            activity.map((item) => (
                                <ActivityFeedRow
                                    key={item.id}
                                    item={item}
                                    onPress={() =>
                                        navigation.navigate("ConversationDetail", {
                                            enquiryId: item.enquiry_id,
                                        })
                                    }
                                />
                            ))
                        )}
                    </Card>
                </View>
            </ScrollView>
        </SafeAreaView>
    );
}